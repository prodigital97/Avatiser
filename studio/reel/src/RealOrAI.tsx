import { useEffect, useState } from 'react';
import { AbsoluteFill, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import '@fontsource/montserrat/400.css';
import { Grain } from './components/Grain';

const useFont = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => { document.fonts.load('400 60px Montserrat').then(() => continueRender(handle)); }, [handle]);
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
};

export type RealOrAIProps = { caption: string[]; shots: RoaShot[] };

export const ROA_FPS = 30;
export const roaDuration = (p: RealOrAIProps) => p.shots.reduce((a, s) => a + s.frames, 0);

const ShotLayer: React.FC<{ s: RoaShot }> = ({ s }) => {
  const f = useCurrentFrame();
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

export const RealOrAI: React.FC<RealOrAIProps> = ({ caption, shots }) => {
  useFont();
  let at = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      {shots.map((s, i) => {
        const start = at; at += s.frames;
        return (
          <Sequence key={i} from={start} durationInFrames={s.frames} name={`shot-${i + 1}`}>
            <ShotLayer s={s} />
            {i === 0 && <Question lines={caption} />}
          </Sequence>
        );
      })}
      <Grain />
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
