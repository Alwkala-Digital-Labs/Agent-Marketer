import {useEffect, useState} from 'react';
import {loadFont} from '@remotion/fonts';
import {continueRender, delayRender, staticFile} from 'remotion';

export type BrandFontConfig = {
  display_family: string;
  body_family: string;
  display_font: string;
  body_font: string;
};

let cachedKey = '';
let cachedPromise: Promise<void> | null = null;

export const loadBrandFonts = (config: BrandFontConfig): Promise<void> => {
  const key = `${config.display_family}|${config.display_font}|${config.body_family}|${config.body_font}`;
  if (cachedPromise && cachedKey === key) {
    return cachedPromise;
  }
  cachedKey = key;
  cachedPromise = Promise.all([
    loadFont({
      family: config.display_family,
      url: staticFile(config.display_font),
      weight: '400 900',
    }),
    loadFont({
      family: config.body_family,
      url: staticFile(config.body_font),
      weight: '400 900',
    }),
  ]).then(() => undefined);
  return cachedPromise;
};

export const useBrandFonts = (config: BrandFontConfig): boolean => {
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender('brand-fonts'));

  useEffect(() => {
    let active = true;
    loadBrandFonts(config)
      .then(() => {
        if (active) setReady(true);
        continueRender(handle);
      })
      .catch(() => {
        // Keep render moving using declared fallback font if local font fails to load.
        if (active) setReady(true);
        continueRender(handle);
      });
    return () => {
      active = false;
    };
  }, [config, handle]);

  return ready;
};
