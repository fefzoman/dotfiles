const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { spawnSync } = require('node:child_process');
const { DatabaseSync, backup } = require('node:sqlite');

async function apply(database, profileId, updates) {
  const chunks = '/Applications/Orca.app/Contents/Resources/app.asar.unpacked/out/main/chunks';
  const files = fs.readdirSync(chunks);
  const file = files.find(name => /^profile-state-sqlite-authority-.*\.js$/.test(name))
    ?? files.find(name => /^node-worker-zodfree-[\w-]{8}\.js$/.test(name));
  const authorities = file ? Object.values(require(path.join(chunks, file))).filter(candidate =>
    ['readSerializedState', 'writeSerializedDomains', 'close'].every(method =>
      typeof candidate?.prototype?.[method] === 'function')) : [];
  if (authorities.length !== 1) {
    throw new Error('This Orca version is unsupported. No settings changed.');
  }
  const [Authority] = authorities;
  const authority = new Authority(database, profileId);
  try {
    const state = JSON.parse(authority.readSerializedState());
    const themes = state.settings.terminalCustomThemes ?? [];
    const ids = new Set(updates.terminalCustomThemes.map(theme => theme.id));
    const settings = { ...state.settings, ...updates, terminalCustomThemes: [
      ...themes.filter(theme => !ids.has(theme.id)), ...updates.terminalCustomThemes
    ] };
    const source = new DatabaseSync(database, { readOnly: true });
    try {
      const destination = `${database}.bak.${Date.now()}`;
      fs.closeSync(fs.openSync(destination, 'wx', 0o600));
      await backup(source, destination);
    } finally {
      source.close();
    }
    authority.writeSerializedDomains([{ domain: 'settings', payload: JSON.stringify(settings) }]);
  } finally {
    authority.close();
  }
}

if (require.main === module) {
  const running = spawnSync('pgrep', ['-x', 'Orca']);
  if (running.status !== 1) {
    console.error('Quit Orca before running this command. No settings changed.');
    process.exitCode = 1;
  } else {
    const profileId = 'local-default';
    const database = path.join(os.homedir(), 'Library/Application Support/orca/profiles', profileId, 'profile-state.db');
    apply(database, profileId, require('./orca.json')).then(() => {
      console.log('Applied Alacritty styling. Open Orca to use it.');
    }).catch(error => { console.error(error.message); process.exitCode = 1; });
  }
}

module.exports = { apply };
