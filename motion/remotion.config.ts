/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);
// The remotion.media browser download host is blocked in this environment; use the
// preinstalled Chrome Headless Shell of the same major version (158).
Config.setBrowserExecutable("/opt/pw-browsers/chromium_headless_shell");
Config.setJpegQuality(92);
