#!/usr/bin/env node
'use strict';
const { main } = require('./scripts/journey');
if (require.main === module) main('web').catch(error => { console.error(error.message); process.exitCode = 1; });
module.exports = { main: argv => main('web', argv) };
