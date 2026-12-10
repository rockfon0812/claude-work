cd /d/Projects/lol-shorts-agent
P=.venv/Scripts/python.exe
D=data/work/2026-12-10_muse/img
$P tools/genimg.py "a single modern smartphone lying on a dark desk at night, its blank screen glowing with intense blue and violet light, light rays and soft bokeh, futuristic mood, blank screen" $D/phone.png --aspect 9:16 --seed 11
$P tools/genimg.py "rows of cloud data center server racks in a dark hall, glowing blue status lights, long corridor perspective, cold blue atmosphere" $D/server.png --aspect 9:16 --seed 12
$P tools/genimg.py "an open laptop on a wooden desk with a coffee cup, blank glowing screen, cozy morning light, minimal workspace, blank screen" $D/laptop.png --aspect 9:16 --seed 13
$P tools/genimg.py "view from an airplane window above the clouds at golden sunset, wing visible, travel mood" $D/plane.png --aspect 9:16 --seed 14
$P tools/genimg.py "a metal padlock and a shield shape made of glowing blue light floating in dark space, cyber security concept, abstract" $D/lock.png --aspect 9:16 --seed 15
$P tools/genimg.py "a paper envelope and blank paper forms floating in the air with soft blue glow, dark background, abstract digital concept" $D/mail.png --aspect 9:16 --seed 16
