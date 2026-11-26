## dir2esse3

### Installazione

1. Installare Docker Desktop sul proprio dispositivo
<<<<<<< HEAD
2. Da linea di comando, eseguire `docker pull ghcr.io/andreabellora/dir2esse3:0.2.1`
=======
2. Da linea di comando, eseguire `docker pull ghcr.io/andreabellora/dir2esse3:0.2.0`
>>>>>>> c536b04fb945a3f6695039fee4422262a7597968

### Istruzioni per l'uso

1. Scaricare da DIR i file di risultati dei quiz (Quiz &rightarrow; Risultati &rightarrow; Scarica tabella dati come Microsoft Excel) 
2. Scaricare le liste degli iscritti da Esse3
3. Copiare tutti i file scaricati in una cartella e aprire un terminale al suo interno  
4. Eseguire il seguente comando, passando tutti i file separati da spazi (2 file nel comando di esempio):
    - In MacOS/Linux:
        ```bash
        docker run --rm -v "${PWD}:/data" \
<<<<<<< HEAD
          ghcr.io/andreabellora/dir2esse3:0.2.1 \
=======
          ghcr.io/andreabellora/dir2esse3:0.2.0 \
>>>>>>> c536b04fb945a3f6695039fee4422262a7597968
          --moodle "/data/<file_risultato_1>" "/data/<file_risultato_2>" \
          --esse3 "/data/<file_esse3_1>" "/data/<file_esse3_2>"
        ```
    - In PowerShell:
        ```powershell
        docker run --rm -v "${PWD}:/data" `
<<<<<<< HEAD
          ghcr.io/andreabellora/dir2esse3:0.2.1 `
=======
          ghcr.io/andreabellora/dir2esse3:0.2.0 `
>>>>>>> c536b04fb945a3f6695039fee4422262a7597968
          --moodle "/data/<file_risultato_1>" "/data/<file_risultato_2>" `
          --esse3 "/data/<file_esse3_1>" "/data/<file_esse3_2>"
        ```