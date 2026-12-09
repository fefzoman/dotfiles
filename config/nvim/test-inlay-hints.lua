-- Run: nvim --headless -i NONE -n -u config/nvim/init.vim '+luafile config/nvim/test-inlay-hints.lua' +cquit
assert(vim.fn.maparg('Q', 'n') == '', 'Q should keep its default outside LSP buffers')
vim.cmd.edit(vim.fn.fnameescape(vim.fn.tempname() .. '.cpp'))
vim.api.nvim_buf_set_lines(0, 0, -1, false, { 'int main() { auto value = 42; return value; }' })

local hints = vim.lsp.inlay_hint
local buffer = { bufnr = vim.api.nvim_get_current_buf() }
local function wait_for_hints()
  assert(vim.wait(5000, function() return #hints.get(buffer) > 0 end), 'clangd did not provide inlay hints')
end

wait_for_hints()
vim.api.nvim_feedkeys('Q', 'mx', false)
assert(not hints.is_enabled(buffer) and #hints.get(buffer) == 0, 'Q should clear hints')
assert(hints.is_enabled(), 'Q should not change the global default')
vim.api.nvim_feedkeys('Q', 'mx', false)
wait_for_hints()
vim.cmd('qa!')
