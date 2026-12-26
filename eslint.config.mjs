// ESLint flat config for the plugin's JavaScript (the 3D view, plugin/skills/core/viewer.js), a plain browser script.
// The core rules are listed here, so no plugin package is needed: `npx eslint@10 plugin/skills/` runs it.
// The page's own names: a script that declares one of the browser's at the top (const top = ...) fails to load
// at all, so no-redeclare checks them too.
const readonly = names => Object.fromEntries(names.map(n => [n, 'readonly']));

export default [{
  files: ['plugin/skills/**/*.js'],
  languageOptions: {
    ecmaVersion: 2022,
    sourceType: 'script',
    globals: readonly(['window', 'document', 'location', 'requestAnimationFrame', 'cancelAnimationFrame',
      'setTimeout', 'clearTimeout', 'Float32Array', 'Uint16Array', 'Uint32Array',
      'top', 'self', 'parent', 'frames', 'opener', 'name', 'status', 'history', 'navigator', 'screen', 'event',
      'origin', 'length', 'closed', 'external']),
  },
  rules: {
    'no-undef': 'error', 'no-unused-vars': 'error', 'no-redeclare': ['error', { builtinGlobals: true }], 'no-dupe-keys': 'error',
    'no-unreachable': 'error', 'no-const-assign': 'error', 'no-empty': 'error', 'no-fallthrough': 'error',
    'no-self-assign': 'error', 'no-unsafe-negation': 'error', 'no-useless-escape': 'error', 'no-cond-assign': 'error',
    'no-constant-condition': 'error', 'no-dupe-else-if': 'error', 'no-duplicate-case': 'error', 'no-func-assign': 'error',
    'no-sparse-arrays': 'error', 'no-unused-expressions': 'error', 'use-isnan': 'error', 'valid-typeof': 'error',
    eqeqeq: 'error', 'prefer-const': 'error', 'no-var': 'error',
  },
}];
