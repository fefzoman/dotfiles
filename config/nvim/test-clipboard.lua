-- Run: nvim --headless -i NONE -n -u config/nvim/init.vim '+luafile config/nvim/test-clipboard.lua' +cquit
vim.cmd([[
let g:clipboard = {
  \ 'copy': {'+': {lines, type -> extend(g:, {'copied': [lines, type]})}},
  \ 'paste': {'+': {-> g:copied}},
  \ }
]])
vim.api.nvim_buf_set_lines(0, 0, -1, false, { 'one two', 'three' })

vim.cmd('normal yy')
assert(vim.deep_equal(vim.g.copied, { { 'one two', '' }, 'V' }), 'yy should copy a line')
vim.cmd('normal yw')
assert(vim.deep_equal(vim.g.copied, { { 'one ' }, 'v' }), 'yw should copy a characterwise motion')
vim.cmd('normal 0vly')
assert(vim.fn.getreg('+') == 'on', 'visual y should copy the selection')
vim.cmd('normal 0"ay$')
assert(vim.fn.getreg('a') == 'one two' and vim.fn.getreg('+') == 'on', 'named yanks should stay private')
vim.cmd('normal ddp')
assert(vim.api.nvim_get_current_line() == 'one two' and vim.fn.getreg('+') == 'on', 'delete and paste should stay local')
vim.cmd('normal 0lvl d')
assert(vim.api.nvim_get_current_line() == 'o two' and vim.fn.getreg('+') == 'ne', 'visual cut should remove and copy the selection')
vim.api.nvim_feedkeys(' dd', 'mx', false)
assert(vim.api.nvim_get_current_line() == 'three', 'line cut should remove the line')
assert(vim.deep_equal(vim.g.copied, { { 'o two', '' }, 'V' }), 'line cut should copy linewise')
vim.cmd('qa!')
