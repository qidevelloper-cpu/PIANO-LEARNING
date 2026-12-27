# Écoute au micro, mesurée sur de vrais pianos

Sons : Salamander Grand Piano et tonejs-instrument-piano (CC BY 3.0), à télécharger, pas copiés ici.

    mkdir -p /tmp/vp && cd /tmp/vp && npm i @audio-samples/piano-velocity8 @audio-samples/piano-mp3-velocity5 tonejs-instrument-piano-mp3
    python3 DEPOT/tests/vrai-piano/prep.py
    node DEPOT/tests/vrai-piano/mesure.js 4

`chant.mp3` : 42 secondes de piano, faites avec les sons libres Salamander Grand Piano (Alexander Holm, CC BY). Il sert à `tests/aide.py`.
