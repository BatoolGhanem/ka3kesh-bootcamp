// Generates the favicon, app icons and site logo from Ka3kesh's logo, and the site banner from
// lab.config.mts. Runs before every build and dev server (npm's predev/prebuild).
// It only writes files that are missing: delete them to have them redrawn after
// changing the logo or the colour.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import lab from '../lab.config.mts'
import { render } from '../.vitepress/og.mts'

const pub = fileURLToPath(new URL('../public/', import.meta.url))
const code = lab.code.toUpperCase()
const wrote: string[] = []

function write(rel: string, data: string | Buffer) {
  const file = join(pub, rel)
  if (existsSync(file)) return
  mkdirSync(dirname(file), { recursive: true })
  writeFileSync(file, data)
  wrote.push(rel)
}

// Ka3kesh's logo (brand/ka3kesh-logo.svg, 1020 x 850) is the source of every icon. It is 440 KB of
// paths, too heavy to load on every page, so the site uses PNGs rendered from it. The nav bar, home page
// and footer use public/logo.webp: this logo at 480 px wide (rsvg-convert -w 480, then cwebp -q 90).
const logo = readFileSync(fileURLToPath(new URL('../brand/ka3kesh-logo.svg', import.meta.url)), 'utf8')
const inner = logo.replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').replace(/<metadata[\s\S]*?<\/metadata>/g, '')
const LW = 1020, LH = 850
// The logo centred on a square: `pad` is the margin as a fraction of the side; `bg` fills it, or none
const square = (pad: number, bg?: string) => {
  const side = LW, s = 1 - 2 * pad
  const x = pad * side, y = (side - LH * s) / 2
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${side} ${side}">`
    + (bg ? `<rect width="${side}" height="${side}" fill="${bg}"/>` : '')
    + `<g transform="translate(${x} ${y}) scale(${s})">${inner}</g></svg>`
}

const { Resvg } = await import('@resvg/resvg-js')
const png = (svg: string, size: number) => new Resvg(svg, { fitTo: { mode: 'width', value: size } }).render().asPng()
write('icons/favicon-32x32.png', png(square(0), 32))
write('icons/favicon-96x96.png', png(square(0), 96))
write('icons/pwa-192x192.png', png(square(0.04), 192))
write('icons/pwa-512x512.png', png(square(0.04), 512))
write('icons/maskable-512x512.png', png(square(0.2, '#ffffff'), 512))   // edge to edge, logo in the safe zone
write('apple-touch-icon.png', png(square(0.1, '#ffffff'), 180))

// The site's own link preview: the course number big, in the same style as the experiments' previews
if (!existsSync(join(pub, 'og.png'))) {
  const digits = 'ESP32'
  write('og.png', await render({ code, name: lab.name, host: lab.host, accent: lab.accent.dark, platform: lab.platform },
    { title: lab.name, number: digits, path: '', url: `${lab.host}` }))
}

write('robots.txt', `User-agent: *\nAllow: /\n\nSitemap: https://${lab.host}/sitemap.xml\n`)

if (wrote.length) console.log(`brand: generated ${wrote.join(', ')}`)
