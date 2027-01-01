#!/bin/bash
# jogo.sh pasta args... : roda o motor no Wine, desenho por software
o=/root/w/$1; shift; rm -rf $o; mkdir -p $o; cd /root/w/run
env -i HOME=/root/w/casa PATH=/usr/bin:/bin USER=root LANG=C.UTF-8 WINEPREFIX=/root/w/pfx WINEDEBUG=-all WINEDLLOVERRIDES="d3dcompiler_47=n;mscoree,mshtml=" VKD3D_CONFIG=virtual_heaps VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_LAYER_PATH=/root/w/lay VK_INSTANCE_LAYERS=VK_LAYER_SP_sp timeout ${T:-280} xvfb-run -a -s "-screen 0 1280x720x24" wine /root/w/src0/build/motor.exe 'Z:\root\w\src0\game' --foto "Z:\\root\\w\\$(basename $o)" --mudo --sem-painel "$@" > $o/log.txt 2>&1; echo "rc $?" >> $o/log.txt
