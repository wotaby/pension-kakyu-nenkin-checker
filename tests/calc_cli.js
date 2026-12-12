const c = require('../calc.js');
let s = ''; process.stdin.on('data', d => s += d).on('end', () => {
  console.log(JSON.stringify(JSON.parse(s).map(p => c.calculate(p))));
});
