# Kuutamosonaatti

Beethovenin pianosonaatti op. 27 nro 2, kaikki kolme osaa kertauksineen midisidiousin GM-flyygelillä.

    sovitukset/kuutamosonaatti/tee.sh ../midisidious

Tulos on kansiossa `target/sovitukset/kuutamosonaatti/`.

- **Nuotit:** Craig Stuart Sappin Humdrum-tiedostot (lähde Durand 1915). `tee.sh` hakee ne, eikä niitä ole
  tässä repossa, koska niillä ei ole lisenssiä.
- **Tulkinta** (`sovitus.py`): tempot, pedaali, voimakkuudet ja trillit partituurin merkeistä. 1. osassa pedaali
  vaihtuu basson mukana. 3. osassa pedaali on sf-soinnuissa, kadenssissa ja lopun arpeggioissa.
- **Äänet** (`cc.sh`): 192 ääntä ja kieltä, koska flyygelin nuotti vie kaksi ja pedaali pitää ne soimassa.
