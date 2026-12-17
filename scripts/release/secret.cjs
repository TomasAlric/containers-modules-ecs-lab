// Keep the PAT out of argv, GITHUB_ENV, GITHUB_OUTPUT, files and artifacts.
const { spawnSync } = require('node:child_process');
const { join } = require('node:path');

const region = 'us-east-1';
const secret = 'release-automation/github/release-please';

function tokenFromResponse(raw) {
  try {
    const current = JSON.parse(JSON.parse(raw));
    const token = current?.github_pat;
    if (typeof token === 'string' && /^github_pat_[A-Za-z0-9_]{20,240}$/.test(token)) return token;
  } catch {
    // Parse errors can contain secret contents.
  }
  throw Error('Invalid PAT secret structure');
}

function authenticatedChild(env, token) {
  const clean = Object.fromEntries(Object.entries(env)
    .filter(([key]) => !/^(AWS_|ACTIONS_ID_TOKEN_|GH_TOKEN$|GITHUB_TOKEN$|GH_ENTERPRISE_TOKEN$|GITHUB_ENTERPRISE_TOKEN$)/.test(key)));
  return { ...clean, GH_TOKEN: token, GH_PROMPT_DISABLED: '1' };
}

function run(read = spawnSync, parent = process.env, mask = token => process.stdout.write('::add-mask::' + token + '\n')) {
  const response = read('aws', ['--no-cli-pager', '--region', region, 'secretsmanager', 'get-secret-value',
    '--secret-id', secret, '--version-stage', 'AWSCURRENT', '--query', 'SecretString', '--output', 'json'],
  { env: { ...parent, AWS_PAGER: '', AWS_CLI_AUTO_PROMPT: 'off' },
    stdio: ['ignore', 'pipe', 'ignore'], encoding: 'utf8', timeout: 30000, maxBuffer: 128 * 1024 });
  if (response.status !== 0) throw Error('Unable to read current PAT from Secrets Manager');
  const token = tokenFromResponse(response.stdout);
  mask(token);
  const child = read(process.execPath, [join(__dirname, 'manage.cjs'), 'write'],
    { env: authenticatedChild(parent, token), stdio: ['ignore', 'pipe', 'pipe'],
      encoding: 'utf8', timeout: 240000, maxBuffer: 256 * 1024 });
  if (child.status !== 0 && child.stderr?.split('\n').includes('Release Actions artifact read probe failed.')) {
    throw Error('Release Actions artifact read probe failed.');
  }
  if (child.status !== 0) throw Error('Protected writer failed. Verify credentials, prerequisites and recovery coordinates.');
  // Allow only the controller's public receipts through to the job log.
  for (const line of child.stdout.split('\n')) {
    if (/^Release identity and repository access verified\.$|^Release Actions artifact read verified\.$|^Release PR #[1-9]\d* · v\d+\.\d+\.\d+ · [a-f0-9]{40}$|^https:\/\/github\.com\/TomasAlric\/containers-modules-ecs-lab\/releases\/tag\/v\d+\.\d+\.\d+ · [a-f0-9]{64}$/.test(line)) {
      console.log(line);
    }
  }
}

module.exports = { tokenFromResponse, authenticatedChild, run };
if (require.main === module) {
  try {
    run();
  } catch (error) {
    // Only print diagnostics emitted by this credential reader.
    console.error(error instanceof Error && [
      'Invalid PAT secret structure',
      'Release Actions artifact read probe failed.',
      'Unable to read current PAT from Secrets Manager',
      'Protected writer failed. Verify credentials, prerequisites and recovery coordinates.',
    ].includes(error.message) ? error.message : 'Protected writer did not complete.');
    process.exitCode = 1;
  }
}
