#!/usr/bin/env python3
"""Render every branding icon from icons/orbit_logo.svg.

Needs Pillow and librsvg (librsvg2-2 on Debian/Ubuntu).
"""

import ctypes
import io
import pathlib
import re

from PIL import Image, ImageOps

HERE = pathlib.Path(__file__).resolve().parent
ICONS = HERE / 'icons'
ART = HERE / 'art'
MAC = HERE.parents[1] / 'Telegram' / 'Images.xcassets'
UWP = HERE.parent / 'uwp' / 'AppX' / 'Assets'
MASTER = 2048
ICO_SIZES = [256, 128, 96, 64, 48, 32, 24, 16]

rsvg = ctypes.CDLL('librsvg-2.so.2')
cairo = ctypes.CDLL('libcairo.so.2')
for library, name, result, arguments in (
        (rsvg, 'rsvg_handle_new_from_data', ctypes.c_void_p,
            [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p]),
        (rsvg, 'rsvg_handle_render_document', ctypes.c_int,
            [ctypes.c_void_p] * 4),
        (cairo, 'cairo_image_surface_create', ctypes.c_void_p,
            [ctypes.c_int] * 3),
        (cairo, 'cairo_create', ctypes.c_void_p, [ctypes.c_void_p]),
        (cairo, 'cairo_destroy', None, [ctypes.c_void_p]),
        (cairo, 'cairo_surface_flush', None, [ctypes.c_void_p]),
        (cairo, 'cairo_surface_destroy', None, [ctypes.c_void_p]),
        (cairo, 'cairo_image_surface_get_data', ctypes.c_void_p,
            [ctypes.c_void_p]),
        (cairo, 'cairo_image_surface_get_stride', ctypes.c_int,
            [ctypes.c_void_p])):
    function = getattr(library, name)
    function.restype = result
    function.argtypes = arguments


class Rectangle(ctypes.Structure):
    _fields_ = [(name, ctypes.c_double) for name in 'x y w h'.split()]


def render(svg, size):
    data = svg.encode()
    handle = rsvg.rsvg_handle_new_from_data(data, len(data), None)
    if not handle:
        raise RuntimeError('cannot parse svg')
    surface = cairo.cairo_image_surface_create(0, size, size)
    context = cairo.cairo_create(surface)
    viewport = Rectangle(0, 0, size, size)
    if not rsvg.rsvg_handle_render_document(
            handle, context, ctypes.addressof(viewport), None):
        raise RuntimeError('cannot render svg')
    cairo.cairo_surface_flush(surface)
    stride = cairo.cairo_image_surface_get_stride(surface)
    pixels = ctypes.string_at(
        cairo.cairo_image_surface_get_data(surface), stride * size)
    cairo.cairo_destroy(context)
    cairo.cairo_surface_destroy(surface)
    return Image.frombuffer(
        'RGBa', (size, size), pixels, 'raw', 'BGRa', stride, 1
    ).convert('RGBA')


def scaled(image, size):
    return image.convert('RGBa').resize(
        (size, size), Image.Resampling.LANCZOS).convert('RGBA')


def centered(image, width, height, part):
    side = round(min(width, height) * part)
    result = Image.new('RGBA', (width, height))
    result.paste(
        scaled(image, side), ((width - side) // 2, (height - side) // 2))
    return result


def save(image, path):
    image.save(path, 'PNG', optimize=True)


def save_ico(image, path):
    frames = [scaled(image, size) for size in ICO_SIZES]
    frames[0].save(
        path,
        format='ICO',
        sizes=[(size, size) for size in ICO_SIZES],
        append_images=frames[1:])


def debug_variant(image):
    alpha = image.getchannel('A')
    result = ImageOps.colorize(
        ImageOps.grayscale(image), '#1b2430', '#ffffff', mid='#7a8794')
    result.putalpha(alpha)
    return result


def glyph_svg(source, color, opacity=None):
    # Everything white in the logo is the planet, the first path is the plate.
    paths = re.findall(r'<path d="([^"]+)" fill="white"/>', source)
    group = ' opacity="%s"' % opacity if opacity else ''
    return (
        '<svg width="16px" height="16px" viewBox="216 214 1240 1240"'
        ' version="1.1" xmlns="http://www.w3.org/2000/svg">\n'
        '<g fill="%s"%s>\n%s\n</g>\n</svg>\n') % (
            color,
            group,
            '\n'.join('<path d="%s"/>' % path for path in paths))


def main():
    source = (ICONS / 'orbit_logo.svg').read_text()
    logo = render(source, MASTER)
    debug = debug_variant(logo)

    for image, suffix in ((logo, ''), (debug, '_debug')):
        for size in (16, 32, 48, 64, 128, 256, 512):
            save(scaled(image, size), ART / f'icon{size}{suffix}.png')
            save(scaled(image, size * 2), ART / f'icon{size}{suffix}@2x.png')
        save_ico(image, ART / f'icon256{suffix}.ico')
    for name in (
            'logo_256', 'logo_256_no_margin',
            'business_logo', 'affiliate_logo'):
        save(scaled(logo, 256), ART / f'{name}.png')
    save(scaled(logo, 1024), ART / 'telegram_logo_256.png')

    save(scaled(logo, 500), ICONS / 'logo_500_500.png')
    save(scaled(logo, 1000), ICONS / 'logo_1000_1000.png')
    for name in (
            'logo_1024', 'logo_1024_qr', 'logo_1024_qr_big',
            'logo_1024_qr_white'):
        save(scaled(logo, 1024), ICONS / f'{name}.png')
    save(scaled(debug, 1024), ICONS / 'logo_debug_1024.png')

    for name in ('plane_white', 'tray_monochrome', 'tray_monochrome_attention'):
        (ICONS / f'{name}.svg').write_text(glyph_svg(source, '#ffffff'))
    (ICONS / 'tray_monochrome_mute.svg').write_text(
        glyph_svg(source, '#9e9e9e', 0.5))

    for path in (
            *MAC.glob('Icon.*set/*.png'),
            *UWP.glob('**/*.png')):
        with Image.open(path) as previous:
            width, height = previous.size
        save(centered(logo, width, height, 0.86), path)


if __name__ == '__main__':
    main()
