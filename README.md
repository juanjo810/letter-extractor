
# Letter Extractor

## Overview
This project contains Python utilities for extracting and analyzing musical lyrics from different file formats.

## Files

### `extractorMEI.py`
Extracts lyrics from MEI (Music Encoding Initiative) files. Processes structured music notation and converts lyrics to TXT.

### `extractorXML.py`
Extracts lyrics from MusicXML files. Handles XML-based music notation and provides parsing functionality for music lyrics.

## Usage

### Extract from a single file
```bash
python extractorXML.py "../MX-1951-00-VM-00002.musicxml.xml"
python extractorMEI.py "../sample_file.mei"
```

### Extract from a single file with custom output
```bash
python extractorXML.py "../MX-1951-00-VM-00002.musicxml.xml" -o "./mi_lyrics"
python extractorMEI.py "../sample_file.mei" -o "./mi_lyrics"
```

### Extract from entire directory (all *.xml/*.mei files recursively)
```bash
python extractorXML.py "./xml_carpeta" -o "./lyrics_salida"
python extractorMEI.py "./mei_carpeta" -o "./lyrics_salida"
```


## Requirements
- Python 3.x
- XML parsing libraries (xml.etree or lxml)

