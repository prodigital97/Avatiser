import { useEffect, useState } from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import '@fontsource/montserrat/400.css';
import '@fontsource/instrument-serif/400.css';
import '@fontsource/inter/500.css';
import { Grain } from './components/Grain';

const useFont = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([document.fonts.load('400 60px Montserrat'), document.fonts.load('96px "Instrument Serif"'), document.fonts.load('500 28px Inter')])
      .then(() => continueRender(handle));
  }, [handle]);
};

/* "Real or AI?" format, taken from a 7.7 s viral product reel: four hard cuts, no logo, no end card.
   Shot 1 is a still behind-the-scenes photo of the "shoot" with one question in a white box; the other
   shots are the ad itself. A shot is a clip window or a still (with a slow virtual camera move), and a
   still can dissolve into a second still (draft stand-in for a clip that is not rendered yet). */

export type RoaShot = {
  frames: number;                  // length on the timeline, at 30 fps
  clip?: string;                   // video under public/
  from?: number;                   // clip in-point, seconds
  speed?: number;                  // clip playback rate
  still?: string;                  // image under public/
  toStill?: string;                // optional second still the first dissolves into
  push?: [number, number];         // scale over the shot
  drift?: [number, number];        // x, y drift in % of the frame over the shot
  rotate?: [number, number];       // degrees over the shot (slow orbit feel)
  volume?: number;
  card?: { title: string; sub?: string }; // plain white end card (static, like the reference's logo card)
};

export type RealOrAIProps = { caption: string[]; shots: RoaShot[]; audio?: string; grain?: boolean };

export const ROA_FPS = 30;
export const roaDuration = (p: RealOrAIProps) => p.shots.reduce((a, s) => a + s.frames, 0);

/* Placeholder wordmark until the brand's own logo file is supplied. */
const Card: React.FC<{ title: string; sub?: string }> = ({ title, sub }) => (
  <AbsoluteFill style={{ backgroundColor: '#fff', alignItems: 'center', justifyContent: 'center' }}>
    <div style={{ fontFamily: 'Instrument Serif', fontSize: 132, color: '#161616', letterSpacing: -1 }}>{title}</div>
    {sub && <div style={{ fontFamily: 'Inter', fontWeight: 500, fontSize: 30, letterSpacing: 6, color: '#161616', marginTop: 8 }}>{sub}</div>}
  </AbsoluteFill>
);

const ShotLayer: React.FC<{ s: RoaShot }> = ({ s }) => {
  const f = useCurrentFrame();
  if (s.card) return <Card {...s.card} />;
  const t = interpolate(f, [0, s.frames], [0, 1], { extrapolateRight: 'clamp' });
  const ease = t * t * (3 - 2 * t);
  const sc = s.push ? s.push[0] + (s.push[1] - s.push[0]) * ease : 1;
  const [dx, dy] = s.drift ?? [0, 0];
  const rot = s.rotate ? s.rotate[0] + (s.rotate[1] - s.rotate[0]) * ease : 0;
  const fill = { width: '100%', height: '100%', objectFit: 'cover' as const };
  const mix = s.toStill ? interpolate(f, [s.frames * 0.15, s.frames * 0.85], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 0;
  return (
    <AbsoluteFill style={{ overflow: 'hidden', backgroundColor: '#000' }}>
      <AbsoluteFill style={{ transform: `translate(${dx * ease}%, ${dy * ease}%) scale(${sc}) rotate(${rot}deg)` }}>
        {s.clip ? (
          <OffthreadVideo src={staticFile(s.clip)} trimBefore={Math.round((s.from ?? 0) * ROA_FPS)}
            playbackRate={s.speed ?? 1} volume={s.volume ?? 0.9} style={fill} />
        ) : (
          <>
            <Img src={staticFile(s.still!)} style={fill} />
            {s.toStill && <Img src={staticFile(s.toStill)} style={{ ...fill, position: 'absolute', inset: 0, opacity: mix }} />}
          </>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* The question box: white, rounded, dark Montserrat, upper third, left of centre (as in the reference). */
const Question: React.FC<{ lines: string[] }> = ({ lines }) => (
  <div style={{
    position: 'absolute', left: '11%', width: '78%', top: '19%', padding: '44px 40px',
    background: 'rgba(255,255,255,0.96)', borderRadius: 28, boxShadow: '0 6px 30px rgba(0,0,0,0.12)',
    fontFamily: 'Montserrat', fontWeight: 400, fontSize: 60, lineHeight: 1.22, color: '#141414', textAlign: 'center',
  }}>
    {lines.map((l, i) => <div key={i}>{l}</div>)}
  </div>
);

export const RealOrAI: React.FC<RealOrAIProps> = ({ caption, shots, audio, grain = true }) => {
  useFont();
  let at = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      {shots.map((s, i) => {
        const start = at; at += s.frames;
        return (
          <Sequence key={i} from={start} durationInFrames={s.frames} name={`shot-${i + 1}`}>
            <ShotLayer s={s} />
            {i === 0 && caption.length > 0 && <Question lines={caption} />}
          </Sequence>
        );
      })}
      {audio && <Audio src={staticFile(audio)} />}
      {grain && <Grain />}
    </AbsoluteFill>
  );
};

const P = (n: string) => `skinbell-roa/${n}`;

/* SkinBell UltraSmart SPF 50+: the same format, sunscreen-specific props (a beach day, not jewellery).
   Timings match the reference: 1.0 s / 2.7 s / 2.07 s / 1.93 s. S2 and S3 are stills until the MAGI clips land. */
export const skinbellRealOrAI: RealOrAIProps = {
  caption: ['Real commercial', 'shoot or AI?'],
  shots: [
    { frames: 30, still: P('S1-bts.jpg') },                                                         // behind the scenes, hand on the bottle
    { frames: 81, still: P('S2-before.jpg'), toStill: P('S2-after.jpg'), push: [1.0, 1.06] },       // sand pours around the bottle
    { frames: 62, still: P('S3-ice.jpg'), push: [1.02, 1.06], drift: [0, 1.2] },                    // ice, condensation, cold mist
    { frames: 59, still: P('S4-peg.jpg'), push: [1.04, 1.0], rotate: [-0.6, 0.6] },                 // hung out in the sun
  ],
};

const R = (n: string) => `skinbell-ritual/${n}.jpg`;
const C = (n: string) => `skinbell-ritual/clips/${n}.mp4`;

/* "Sun Ritual": the styling flow of a 5.8 s macro skincare spec ad on UltraSmart. Ten hard cuts (0.17-1.2 s),
   clean high-key product beats alternating with warm macro textures, a round "pearl" motif carried from shot to
   shot, sound-designed only (studio/tools/sfx_design.py), static white end card. MAGI-2 clips (Poyo, cropped 16:9 -> 9:16) plus three flash stills. */
export const skinbellSunRitual: RealOrAIProps = {
  caption: [],
  audio: 'skinbell-ritual-refaudio.wav',   // the reference reel's own soundtrack; same frame counts, so cues land on our cuts
  shots: [
    { frames: 23, clip: C('A1-hero'), from: 0.0, speed: 3.0, volume: 0 },              // accelerating push-in + dutch roll
    { frames: 18, clip: C('A2-pump'), from: 1.0, speed: 1.6, volume: 0 },              // pearl swells at the nozzle
    { frames: 7, still: R('A3-skin'), push: [1.04, 1.08], drift: [-2, 0] },            // fingertip sweep
    { frames: 9, still: R('A4-face'), push: [1.02, 1.05] },                            // eyes closed, it vanishes
    { frames: 16, clip: C('A5-beads'), from: 0.4, speed: 1.4, volume: 0 },             // beads drift on the diagonal
    { frames: 20, clip: C('A6-veil'), from: 1.0, speed: 1.2, volume: 0 },              // airy texture
    { frames: 14, clip: C('A7-press'), from: 0.2, speed: 3.0, volume: 0 },             // fingertip press
    { frames: 11, clip: C('A8-cap'), from: 0.3, speed: 4.5, volume: 0 },               // cap glides down onto the bottle
    { frames: 5, still: R('A9-touch'), push: [1.06, 1.1] },                            // pearl meets fingertip
    { frames: 36, clip: C('A10-hands'), from: 0.6, speed: 1.3, volume: 0 },            // hands, falling pearls
    { frames: 16, card: { title: 'SkinBell', sub: 'ULTRASMART SPF 50+ PA+++' } },      // static card, sound tails out
  ],
};

const V2 = (n: string) => `skinbell-ritual-v2/${n}`;

/* Sun Ritual v2 (after QA): Kling 4.0 Image stills framed from Blender clay frames, Wan 3.0 clips in native 9:16.
   This preset is the motion preview: 480P Wan drafts where approved, stills elsewhere, until the 1080P finals land. */
export const skinbellSunRitualV2: RealOrAIProps = {
  caption: [],
  audio: 'skinbell-ritual-refaudio.wav',
  shots: [
    { frames: 23, clip: V2('B1-hero_draft.mp4'), from: 0.0, speed: 2.6, volume: 0 },
    { frames: 18, clip: V2('B2-pump_draft.mp4'), from: 0.5, speed: 1.4, volume: 0 },
    { frames: 7, still: V2('B3-sweep.jpg'), push: [1.0, 1.04], drift: [-1.5, 0] },
    { frames: 9, still: V2('B4-blend.jpg'), push: [1.02, 1.05] },
    { frames: 16, clip: V2('B5-beads_draft.mp4'), from: 0.3, speed: 1.2, volume: 0 },
    { frames: 20, still: V2('B6-ribbon.jpg'), push: [1.0, 1.05], drift: [1, -1] },
    { frames: 14, clip: V2('B7-press_draft.mp4'), from: 0.2, speed: 2.2, volume: 0 },
    { frames: 11, still: V2('B8-cap.jpg'), push: [1.0, 1.02], drift: [0, 1.5] },
    { frames: 5, still: V2('B9-touch.jpg'), push: [1.04, 1.07] },
    { frames: 36, still: V2('B10-hands.jpg'), push: [1.0, 1.05], rotate: [1, 0] },
    { frames: 16, card: { title: 'SkinBell', sub: 'ULTRASMART SPF 50+ PA+++' } },
  ],
};
