#!/usr/bin/env python3
"""Packs an already built Orbit binary as a strict snap (base core24).

    snap/local/build-snap.py <Orbit binary> <folder with .deb files> <output folder>

The .deb folder must hold libxcb-record0, libxcb-cursor0 and libgeoclue-2-0
from Ubuntu 24.04 (apt-get download ...): the GNOME platform snap lacks them.
Launcher scripts come from the installed snapcraft snap, the layout mirrors
its "gnome" extension. Needs no root and no container.
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile

NAME = 'orbit-desktop'
TRIPLET = 'x86_64-linux-gnu'
REPO = pathlib.Path(__file__).resolve().parents[2]
EXTENSIONS = pathlib.Path('/snap/snapcraft/current/share/snapcraft/extensions')
RESOURCES = REPO / 'Telegram/Resources/OwpenGram'

SNAP_YAML = '''\
name: {name}
title: Orbit
version: {version}
summary: Messenger for chats, groups, channels and calls
description: |
  Orbit is a desktop messenger: private chats, groups, channels, voice and
  video calls, and file sharing, synced across your devices.

  Orbit connects only to the Orbit server and uses Orbit numbers (+384).
  You can get a number right from the sign-in screen.

  Orbit — це месенджер для комп'ютера: приватні чати, групи, канали,
  голосові та відеодзвінки й обмін файлами. Номер Orbit (+384) можна
  отримати просто з екрана входу.

  Calls need access to the microphone and camera:

      sudo snap connect {name}:audio-record
      sudo snap connect {name}:camera

  Orbit is an independent app based on the open source code of Telegram
  Desktop and OwpenGram. It is not affiliated with or endorsed by Telegram.
license: GPL-3.0
architectures: [amd64]
base: core24
assumes: [command-chain, snapd2.43]
confinement: strict
grade: stable
links:
  website:
    - https://getorbit.click/
  source-code:
    - https://github.com/sshqq/orbit-desktop
apps:
  {name}:
    command: usr/bin/{name}
    command-chain:
      - snap/command-chain/gpu-2404-wrapper
      - snap/command-chain/desktop-launch
    common-id: click.getorbit.desktop
    autostart: {name}_{name}.desktop
    plugs:
      - audio-playback
      - audio-record
      - camera
      - desktop
      - desktop-legacy
      - gsettings
      - home
      - network
      - network-bind
      - network-status
      - opengl
      - removable-media
      - wayland
      - x11
    slots: [mpris]
environment:
  SNAP_DESKTOP_RUNTIME: $SNAP/gnome-platform
  GTK_USE_PORTAL: '1'
  LD_LIBRARY_PATH: ${{SNAP_LIBRARY_PATH}}${{LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}}:$SNAP/usr/lib/{triplet}
  PATH: $SNAP/usr/bin:$PATH
plugs:
  desktop:
    mount-host-font-cache: false
  gpu-2404:
    interface: content
    target: $SNAP/gpu-2404
    default-provider: mesa-2404
  gnome-46-2404:
    interface: content
    target: $SNAP/gnome-platform
    default-provider: gnome-46-2404
  gtk-3-themes:
    interface: content
    target: $SNAP/data-dir/themes
    default-provider: gtk-common-themes
  icon-themes:
    interface: content
    target: $SNAP/data-dir/icons
    default-provider: gtk-common-themes
  sound-themes:
    interface: content
    target: $SNAP/data-dir/sounds
    default-provider: gtk-common-themes
hooks:
  configure:
    command-chain: [snap/command-chain/hooks-configure-fonts]
    plugs: [desktop]
layout:
  /var/tmp:
    type: tmpfs
  /usr/share/libdrm:
    bind: $SNAP/gpu-2404/libdrm
  /usr/share/drirc.d:
    symlink: $SNAP/gpu-2404/drirc.d
  /usr/share/X11/XErrorDB:
    symlink: $SNAP/gpu-2404/X11/XErrorDB
  /usr/lib/{triplet}/webkit2gtk-4.1:
    bind: $SNAP/gnome-platform/usr/lib/{triplet}/webkit2gtk-4.1
  /usr/lib/{triplet}/libproxy:
    bind: $SNAP/gnome-platform/usr/lib/{triplet}/libproxy
  /usr/share/xml/iso-codes:
    bind: $SNAP/gnome-platform/usr/share/xml/iso-codes
'''

def put(source, target, mode=0o644):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    target.chmod(mode)

def write(target, text, mode=0o644):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
    target.chmod(mode)

def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    os.umask(0o022)
    binary, debs, output = (pathlib.Path(a).resolve() for a in sys.argv[1:])
    version = re.search(r'^AppVersionStr\s+(\S+)', (REPO
        / 'Telegram/build/version').read_text(), re.M).group(1)

    with tempfile.TemporaryDirectory(dir=output) as temp:
        root = pathlib.Path(temp) / 'root'
        root.mkdir(mode=0o755)
        write(root / 'meta/snap.yaml', SNAP_YAML.format(
            name=NAME, version=version, triplet=TRIPLET))
        write(root / 'meta/hooks/configure', '#!/bin/sh\n', 0o755)

        executable = root / 'usr/bin' / NAME
        put(binary, executable, 0o755)
        subprocess.run(['strip', executable], check=True)

        chain = root / 'snap/command-chain'
        scripts = EXTENSIONS / 'desktop/command-chain'
        for script in ('desktop-launch', 'hooks-configure-fonts', 'run'):
            put(scripts / script, chain / script, 0o755)
        write(chain / 'gpu-2404-wrapper', (EXTENSIONS
            / 'gpu/command-chain/gpu-wrapper').read_text().replace(
                '%GPU_INTERFACE%', 'gpu-2404'), 0o755)

        for package in ('libxcb-record0', 'libxcb-cursor0', 'libgeoclue-2-0'):
            deb, = debs.glob(package + '_*_amd64.deb')
            subprocess.run(['dpkg-deb', '-x', deb, root], check=True)

        # Changelog links that lead out of the snap.
        for link in (root / 'usr/share/doc').rglob('*'):
            if link.is_symlink():
                link.unlink()

        # Mount points of the content snaps.
        for folder in ('gnome-platform', 'gpu-2404', 'data-dir/themes',
                'data-dir/icons', 'data-dir/sounds'):
            (root / folder).mkdir(parents=True, exist_ok=True)

        gui = root / 'meta/gui'
        # The name Platform::ApplicationIconName() builds inside a snap.
        icon = f'snap.{NAME}.'
        art = RESOURCES / 'art'
        put(art / 'icon512.png', gui / 'icon.png')
        for size in (16, 32, 48, 64, 128, 256, 512):
            put(art / f'icon{size}.png',
                gui / f'icons/hicolor/{size}x{size}/apps/{icon}.png')
        for state in ('', '_attention', '_mute'):
            put(RESOURCES / f'icons/tray_monochrome{state}.svg',
                gui / 'icons/hicolor/symbolic/apps'
                / f'{icon}{state.replace("_", "-")}-symbolic.svg')

        # An icon by path: a running shell finds a themed one only after re-login.
        desktop = (REPO / 'lib/xdg/click.getorbit.desktop.desktop').read_text()
        desktop = re.sub(r'^(TryExec|DBusActivatable|StartupWMClass)=.*\n', '',
            desktop, flags=re.M)
        desktop = desktop.replace('Exec=Orbit ', f'Exec={NAME} ')
        desktop = desktop.replace('Icon=click.getorbit.desktop',
            'Icon=${SNAP}/meta/gui/icon.png\n'
            f'StartupWMClass={NAME}_{NAME}')
        write(gui / f'{NAME}.desktop', desktop)

        for name in ('LICENSE', 'LEGAL'):
            if (REPO / name).exists():
                put(REPO / name, root / f'usr/share/doc/{NAME}/{name}')

        subprocess.run(['snap', 'pack', '--compression=lzo', root, output],
            check=True)

main()
