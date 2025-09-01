#!/bin/bash

if ! [ -d "$1" ]; then
    echo -e "$1 is Not a directory"
    exit 1
fi

bwrap \
  --bind "$1" / \
  --dev /dev \
  --proc /proc \
  --ro-bind /sys /sys \
  --ro-bind /etc/passwd /etc/passwd \
  --bind /run/user/$(id -u) /run/user/$(id -u) \
  --tmpfs /tmp \
  --bind $HOME $HOME \
  --setenv DISPLAY $DISPLAY \
  --setenv DISPLAY $DISPLAY \
  --setenv XAUTHORITY $XAUTHORITY \
  --setenv HOME $HOME \
  --setenv LANG $LANG \
  --setenv TERM xterm \
  --ro-bind /usr/lib/locale /usr/lib/locale \
  --ro-bind /usr/share/locale /usr/share/locale \
  --ro-bind /usr/share/i18n /usr/share/i18n \
  --ro-bind /tmp/.X11-unix /tmp/.X11-unix \
  /bin/bash
