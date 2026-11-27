-- Run: nvim --headless -i NONE -n -u config/nvim/init.vim '+luafile config/nvim/test-punctuation.lua' +cquit
local line = 'π(){};[]ab'
vim.api.nvim_buf_set_lines(0, 0, -1, false, { line })
local ns = vim.api.nvim_create_namespace('PunctuationTest')
for i, group in ipairs({ 'ExpectedPunctuation', 'ExpectedMatchingPunctuation' }) do
  local col = #line - 2 + i
  vim.api.nvim_set_hl(0, group, i == 2 and { fg = '#1C1C1C', bg = '#87AFAF', bold = true } or { fg = '#C7C7C7' })
  vim.api.nvim_buf_set_extmark(0, ns, 0, col - 1, { end_col = col, hl_group = group })
end

local open = assert(line:find('(', 1, true))
vim.api.nvim_win_set_cursor(0, { 1, open - 1 })
vim.cmd('doautocmd CursorMoved')
vim.cmd('redraw!')

local function attr(col)
  local pos = vim.fn.screenpos(0, 1, col)
  assert(vim.fn.screenchar(pos.row, pos.col) == line:byte(col))
  return vim.fn.screenattr(pos.row, pos.col)
end

local plain, matched = attr(#line - 1), attr(#line)
assert(attr(open) == matched and attr(open + 1) == matched, 'matching parentheses must be bold with dark text on teal')
assert(attr(open + 2) == plain and attr(open + 3) == plain and attr(open + 4) == plain, 'braces and semicolon must be gray')
assert(attr(open + 5) ~= plain and attr(open + 6) ~= plain, 'square brackets must be unchanged')

vim.cmd('qa!')
