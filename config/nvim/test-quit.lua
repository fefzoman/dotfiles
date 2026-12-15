-- Run: nvim --headless -i NONE -n -u config/nvim/init.vim '+luafile config/nvim/test-quit.lua' +cquit
local editor = vim.api.nvim_get_current_win()
local function tree_open()
  return vim.iter(vim.api.nvim_tabpage_list_wins(0)):any(function(win)
    return vim.bo[vim.api.nvim_win_get_buf(win)].filetype == 'neo-tree'
  end)
end

local function open_tree()
  vim.cmd('Neotree show left')
  assert(vim.wait(2000, tree_open), 'Neo-tree did not open')
  vim.api.nvim_set_current_win(editor)
end

open_tree()
assert(#vim.api.nvim_get_autocmds({ group = 'NeoTreeEvent_vim_buffer_modified_set' }) > 0,
  'Neo-tree did not register its modified-buffer event')
vim.cmd.split()
vim.cmd.quit()
assert(tree_open(), 'Quit closed Neo-tree while another editor split was open')

local unsaved = vim.api.nvim_create_buf(false, false)
vim.api.nvim_buf_set_lines(unsaved, 0, -1, false, { 'unsaved' })
local ok, err = pcall(vim.cmd.quit)
assert(not ok and tostring(err):find('No write since last change', 1, true), tostring(err))
assert(vim.bo[unsaved].modified)
vim.bo[unsaved].modified = false

open_tree()
vim.cmd.quit()
error('Quit left Neovim open with only Neo-tree')
