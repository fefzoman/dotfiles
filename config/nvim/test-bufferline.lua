-- Run: nvim --headless -i NONE -n -u config/nvim/init.vim '+luafile config/nvim/test-bufferline.lua' +cquit
assert(vim.o.showtabline == 2 and vim.o.tabline:find('nvim_bufferline', 1, true), 'Bufferline is not visible')
assert(vim.fn.maparg('<Tab>', 'n') == '<Cmd>BufferLineCycleNext<CR>')
assert(vim.fn.maparg('<S-Tab>', 'n') == '<Cmd>BufferLineCyclePrev<CR>')
assert(vim.fn.maparg('<Space>bp', 'n') == '<Cmd>BufferLineTogglePin<CR>')
assert(vim.fn.maparg('<Space>x', 'n') == '<Cmd>bdelete<CR>')
local opts = require('bufferline.config').options
assert(opts.close_command == 'bdelete %d' and opts.right_mouse_command == 'bdelete %d', 'Mouse close must not force deletion')
vim.cmd.quit()
