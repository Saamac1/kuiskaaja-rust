//! 16-bittisen mono-WAV-tiedoston kirjoitus.

use std::io::{self, Write};

/// Kirjoittaa näytteet 16-bittisenä PCM-mono-WAVina.
pub fn write<W: Write>(mut w: W, samples: &[i16], sample_rate: u32) -> io::Result<()> {
    let data_len = u32::try_from(samples.len() * 2)
        .ok()
        .filter(|&n| n <= u32::MAX - 36)
        .ok_or_else(|| io::Error::new(io::ErrorKind::InvalidInput, "liian pitkä WAV-tiedostoksi"))?;
    let mut h = Vec::with_capacity(44 + samples.len() * 2);
    h.extend_from_slice(b"RIFF");
    h.extend_from_slice(&(36 + data_len).to_le_bytes());
    h.extend_from_slice(b"WAVEfmt ");
    h.extend_from_slice(&16u32.to_le_bytes()); // fmt-lohkon koko
    h.extend_from_slice(&1u16.to_le_bytes()); // PCM
    h.extend_from_slice(&1u16.to_le_bytes()); // mono
    h.extend_from_slice(&sample_rate.to_le_bytes());
    h.extend_from_slice(&(sample_rate * 2).to_le_bytes()); // tavua/s
    h.extend_from_slice(&2u16.to_le_bytes()); // tavua/näyte
    h.extend_from_slice(&16u16.to_le_bytes()); // bittiä/näyte
    h.extend_from_slice(b"data");
    h.extend_from_slice(&data_len.to_le_bytes());
    for s in samples {
        h.extend_from_slice(&s.to_le_bytes());
    }
    w.write_all(&h)?;
    w.flush()
}

#[cfg(test)]
mod tests {
    #[test]
    fn header() {
        let mut out = Vec::new();
        super::write(&mut out, &[0, 1, -1], 16000).unwrap();
        assert_eq!(out.len(), 44 + 6);
        assert_eq!(&out[0..4], b"RIFF");
        assert_eq!(u32::from_le_bytes(out[4..8].try_into().unwrap()), 36 + 6);
        assert_eq!(u32::from_le_bytes(out[24..28].try_into().unwrap()), 16000);
        assert_eq!(&out[44..], &[0, 0, 1, 0, 0xFF, 0xFF]);
    }
}
