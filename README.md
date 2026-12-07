## Zagon z Dockerjem

    docker build -t meme-generator .
    docker run -p 5000:5000 meme-generator
    
    http://localhost:5000

## Zagon z docker composom

    docker compose up --build

## Delovanje

1. Uporabnik v HTML obrazcu izbere sliko in vnese zgornji ter spodnji tekst.
2. Flask prejme datoteko (POST).
3. Pillow naloži sliko, nariše besedilo (bela barva, črn obrob) in jo shrani v PNG.
4. Rezultat se prikaže v brskalniku.
