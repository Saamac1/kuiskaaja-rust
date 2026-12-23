//! DSP-palikat: Klatt-resonaattori, RBJ-kaistanpäästö, xorshift-kohina, Rosenberg-pulssi.

use std::f32::consts::PI;

/// Klatt-resonaattori (kaksinapainen, 0 dB DC-vahvistus).
#[derive(Debug, Clone, Copy, Default)]
pub struct Reso {
    a: f32,
    b: f32,
    c: f32,
    y1: f32,
    y2: f32,
}

impl Reso {
    pub fn set(&mut self, f: f32, bw: f32, fs: f32) {
        let t = 1.0 / fs;
        let f = f.min(fs * 0.45);
        self.c = -(-2.0 * PI * bw * t).exp();
        self.b = 2.0 * (-PI * bw * t).exp() * (2.0 * PI * f * t).cos();
        self.a = 1.0 - self.b - self.c;
    }

    #[inline]
    pub fn run(&mut self, x: f32) -> f32 {
        let y = self.a * x + self.b * self.y1 + self.c * self.y2;
        self.y2 = self.y1;
        self.y1 = y;
        y
    }
}

/// RBJ-kaistanpäästö, 0 dB huippu.
#[derive(Debug, Clone, Copy, Default)]
pub struct Bpf {
    b0: f32,
    b2: f32,
    a1: f32,
    a2: f32,
    x1: f32,
    x2: f32,
    y1: f32,
    y2: f32,
}

impl Bpf {
    pub fn set(&mut self, fc: f32, bw: f32, fs: f32) {
        let fc = fc.min(fs * 0.45);
        let w = 2.0 * PI * fc / fs;
        let q = fc / bw.max(1.0);
        let al = w.sin() / (2.0 * q);
        let a0 = 1.0 + al;
        self.b0 = al / a0;
        self.b2 = -al / a0;
        self.a1 = -2.0 * w.cos() / a0;
        self.a2 = (1.0 - al) / a0;
    }

    #[inline]
    pub fn run(&mut self, x: f32) -> f32 {
        let y = self.b0 * x + self.b2 * self.x2 - self.a1 * self.y1 - self.a2 * self.y2;
        self.x2 = self.x1;
        self.x1 = x;
        self.y2 = self.y1;
        self.y1 = y;
        y
    }
}

/// xorshift32-kohinageneraattori, tasajakauma -1..1.
#[derive(Debug, Clone, Copy)]
pub struct Rng(u32);

impl Rng {
    pub fn new(seed: u32) -> Self {
        Rng(seed.max(1))
    }

    #[inline]
    pub fn next(&mut self) -> f32 {
        let mut s = self.0;
        s ^= s << 13;
        s ^= s >> 17;
        s ^= s << 5;
        self.0 = s;
        (s & 0xFFFF) as f32 / 32768.0 - 1.0
    }
}

/// Kaistarajoitetun askeleen korjaus hyppäyksen ympärillä; `t` = etäisyys hyppäyksestä näytteinä.
#[inline]
pub fn poly_blep(t: f32) -> f32 {
    if (0.0..1.0).contains(&t) {
        2.0 * t - t * t - 1.0
    } else if (-1.0..0.0).contains(&t) {
        t * t + 2.0 * t + 1.0
    } else {
        0.0
    }
}

/// Rosenberg-pulssin derivaatta normalisoituna (sulkeutumishuippu -1), x = 0..1 avoin vaihe.
#[inline]
pub fn rosenberg_d(x: f32) -> f32 {
    const XP: f32 = 0.6;
    if x < XP {
        0.5 * (PI / XP) * (PI * x / XP).sin() * (2.0 * (1.0 - XP) / PI)
    } else {
        -(0.5 * PI * (x - XP) / (1.0 - XP)).sin()
    }
}
