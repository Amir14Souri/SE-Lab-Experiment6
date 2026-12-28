export default [{
  files: ['frontend/src/**/*.js', 'scripts/*.mjs'],
  rules: {
    'no-debugger': 'error',
    'no-undef': 'error',
    'no-unused-vars': ['error', { args: 'none', caughtErrors: 'none' }],
    'no-dupe-keys': 'error',
    'no-unreachable': 'error',
    'eqeqeq': 'error',
  },
  languageOptions: {
    globals: Object.fromEntries([
      'window', 'document', 'fetch', 'Node', 'URL', 'location', 'history',
      'console', 'process', 'setTimeout', 'clearTimeout', 'Buffer', 'URLSearchParams',
    ].map(name => [name, 'readonly'])),
  },
}];
