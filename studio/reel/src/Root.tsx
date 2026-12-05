import { Composition } from 'remotion';
import { ShootReel } from './ShootReel';
import { CinematicAd } from './CinematicAd';
import { FPS, reelDuration, skinbellEveryTwoHours, ReelProps } from './reel';
import { CINE_FPS, cineDuration, skinbellCinematic, CineProps } from './cinematic';
import { FastCut } from './FastCut';
import { FC_FPS, fastCutDuration, skinbellLiquidSun, FastCutProps } from './fastcut';
import { RealOrAI, ROA_FPS, roaDuration, skinbellRealOrAI, skinbellSunRitual, skinbellSunRitualV2, RealOrAIProps } from './RealOrAI';

export const Root: React.FC = () => (
  <>
    <Composition
      id="ShootReel"
      component={ShootReel}
      width={1080}
      height={1920}
      fps={FPS}
      durationInFrames={reelDuration(skinbellEveryTwoHours)}
      defaultProps={skinbellEveryTwoHours}
      calculateMetadata={({ props }: { props: ReelProps }) => ({ durationInFrames: reelDuration(props) })}
    />
    <Composition
      id="CinematicAd"
      component={CinematicAd}
      width={1080}
      height={1920}
      fps={CINE_FPS}
      durationInFrames={cineDuration(skinbellCinematic)}
      defaultProps={skinbellCinematic}
      calculateMetadata={({ props }: { props: CineProps }) => ({ durationInFrames: cineDuration(props) })}
    />
    <Composition
      id="FastCut"
      component={FastCut}
      width={1080}
      height={1920}
      fps={FC_FPS}
      durationInFrames={fastCutDuration(skinbellLiquidSun)}
      defaultProps={skinbellLiquidSun}
      calculateMetadata={({ props }: { props: FastCutProps }) => ({ durationInFrames: fastCutDuration(props) })}
    />
    <Composition
      id="RealOrAI"
      component={RealOrAI}
      width={1080}
      height={1920}
      fps={ROA_FPS}
      durationInFrames={roaDuration(skinbellRealOrAI)}
      defaultProps={skinbellRealOrAI}
      calculateMetadata={({ props }: { props: RealOrAIProps }) => ({ durationInFrames: roaDuration(props) })}
    />
    <Composition
      id="SunRitual"
      component={RealOrAI}
      width={1080}
      height={1920}
      fps={ROA_FPS}
      durationInFrames={roaDuration(skinbellSunRitual)}
      defaultProps={skinbellSunRitual}
      calculateMetadata={({ props }: { props: RealOrAIProps }) => ({ durationInFrames: roaDuration(props) })}
    />
    <Composition
      id="SunRitualV2"
      component={RealOrAI}
      width={1080}
      height={1920}
      fps={ROA_FPS}
      durationInFrames={roaDuration(skinbellSunRitualV2)}
      defaultProps={skinbellSunRitualV2}
      calculateMetadata={({ props }: { props: RealOrAIProps }) => ({ durationInFrames: roaDuration(props) })}
    />
  </>
);
