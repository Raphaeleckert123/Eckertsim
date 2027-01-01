#!/bin/bash
# foto.sh pasta args... : roda o motor no wine
o=/root/w/$1; shift; mkdir -p $o /root/w/run; cd /root/w/run
env -i HOME=/root/w/casa PATH=/usr/bin:/bin WINEPREFIX=/root/w/pfx WINEDEBUG=-all WINEDLLOVERRIDES="d3dcompiler_47=n;mscoree,mshtml=" VKD3D_CONFIG=virtual_heaps VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout ${T:-280} xvfb-run -a -s "-screen 0 1280x720x24" wine /root/w/src0/build/motor.exe 'Z:\root\w\src0\game' --foto "Z:\\root\\w\\$(basename $o)" --mudo --tam 1280 720 "$@" > $o/log.txt 2>&1; echo "rc $?" >> $o/log.txt
