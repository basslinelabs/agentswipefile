/**
 * Local Netlify build plugin. onSuccess runs after the deploy is already live,
 * which is when IndexNow can fetch the key file. This event cannot fail a
 * deploy; the script also logs a warning and exits 0 if the ping fails.
 */
const {spawnSync} = require('node:child_process');
const path = require('node:path');

module.exports = {
  onSuccess({constants}) {
    const script = path.join(process.cwd(), 'scripts', 'indexnow.mjs');
    const publishDir = (constants && constants.PUBLISH_DIR) || path.join(process.cwd(), 'dist');
    const env = {
      ...process.env,
      INDEXNOW_IS_LOCAL: constants && constants.IS_LOCAL ? '1' : '0',
    };
    let result;
    try {
      result = spawnSync(process.execPath, [script, publishDir], {stdio: 'inherit', env});
    } catch (error) {
      console.warn(`IndexNow warning: ${error.message}`);
      return;
    }
    if (result.error) {
      console.warn(`IndexNow warning: ${result.error.message}`);
      return;
    }
    if (result.status !== 0) console.warn(`IndexNow warning: ping script exited ${result.status}.`);
  },
};
