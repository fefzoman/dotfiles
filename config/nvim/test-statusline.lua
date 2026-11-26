-- Run: nvim --headless -i NONE -n -u config/nvim/init.vim '+luafile config/nvim/test-statusline.lua' +cquit
local root = vim.fn.tempname()
local repo = root .. '/repo'
vim.fn.mkdir(repo, 'p')

local function git(...)
  local result = vim.fn.systemlist({ 'git', '--git-dir', repo .. '/.git', '--work-tree', repo, ... })
  assert(vim.v.shell_error == 0, table.concat(result, '\n'))
end

local ok, err = pcall(function()
  assert(vim.o.laststatus == 3 and vim.o.cmdheight == 0)
  assert(not vim.o.showmode and not vim.o.showcmd and not vim.o.ruler)
  assert(StatusMode() == '', 'Normal mode should have no label')
  for _, group in ipairs({ 'StatusLine', 'StatusLineNC', 'MinimalStatus', 'MinimalGit' }) do
    local hl = vim.api.nvim_get_hl(0, { name = group, link = false })
    assert(hl.bg == 0x1C1C1C and hl.fg == (group == 'MinimalGit' and 0x87AFAF or 0xC7C7C7), group)
  end

  git('init', '--initial-branch=first')
  vim.fn.writefile({ 'example' }, repo .. '/file.txt')
  vim.cmd.edit(vim.fn.fnameescape(repo .. '/file.txt'))
  assert(StatusBranch() == '   first')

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
