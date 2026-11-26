-- Run: nvim --headless -i NONE -n -u config/nvim/init.vim '+luafile config/nvim/test-statusline.lua' +cquit
local root = vim.fn.tempname()
local repo = root .. '/repo'
vim.fn.mkdir(repo, 'p')

local function git(...)
  local result = vim.fn.systemlist({ 'git', '--git-dir', repo .. '/.git', '--work-tree', repo, ... })
  assert(vim.v.shell_error == 0, table.concat(result, '\n'))
end

local ok, err = pcall(function()
  git('init', '--initial-branch=first')
  vim.fn.writefile({ 'example' }, repo .. '/file.txt')
  vim.cmd.edit(vim.fn.fnameescape(repo .. '/file.txt'))
  assert(vim.o.laststatus == 3 and StatusBranch() == '   first')

  git('symbolic-ref', 'HEAD', 'refs/heads/second%l')
  assert(StatusBranch() == '   first', 'the statusline should use the cached branch')
  vim.cmd('doautocmd FocusGained')
  local status = vim.api.nvim_eval_statusline(vim.o.statusline, { maxwidth = 80 })
  assert(status.str:find(' second%l', 1, true) and status.str:match('1/1:1$'), status.str)

  vim.cmd.edit(vim.fn.fnameescape(root .. '/outside.txt'))
  assert(StatusBranch() == '', 'outside a Git repository, the branch should be hidden')
end)
vim.fn.delete(root, 'rf')
assert(ok, err)
vim.cmd.qa()
