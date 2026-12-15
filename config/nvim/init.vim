set mouse=a
set number
set smarttab
set tabstop=2
set shiftwidth=2
set softtabstop=2
set autoindent termguicolors
set showtabline=0
lua << EOF
vim.opt.fillchars:append({
  eob = ' ',
  vert = '│',
  vertleft = '┤',
  vertright = '├',
  verthoriz = '┼',
  horiz = '─',
  horizup = '┴',
  horizdown = '┬',
})
EOF
set guicursor=n-v-c-sm-i-ci-ve:ver10,r-cr-o:hor20,t:block-blinkon500-blinkoff500-TermCursor
syntax on

augroup ClipboardYank
  autocmd!
  autocmd TextYankPost * if v:event.operator ==# 'y' && empty(v:event.regname) && has('clipboard')
        \ | call setreg('+', v:event.regcontents, v:event.regtype) | endif
augroup END

call plug#begin('~/.local/share/nvim/plugged')
Plug 'ryanoasis/vim-devicons'
Plug 'nvim-lua/plenary.nvim'
Plug 'neovim/nvim-lspconfig'
Plug 'nvim-telescope/telescope.nvim', { 'tag': '*' }
Plug 'kdheepak/lazygit.nvim'
Plug 'MunifTanjim/nui.nvim'
Plug 'nvim-tree/nvim-web-devicons'
Plug 'akinsho/bufferline.nvim', { 'tag': '*' }
Plug 'nvim-neo-tree/neo-tree.nvim', { 'tag': '3.41.0' }
Plug 'dstein64/nvim-scrollview', { 'branch': 'main' }
Plug 'stephpy/vim-yaml'
Plug 'andrewstuart/vim-kubernetes'
Plug 'towolf/vim-helm'
Plug 'hashivim/vim-terraform'
Plug 'nvim-mini/mini.pairs', { 'branch': 'stable' }
Plug 'nvim-mini/mini.surround', { 'branch': 'stable' }
Plug 'nvim-treesitter/nvim-treesitter', { 'do': ':TSUpdate' }

call plug#end()

let g:scrollview_excluded_filetypes = ['neo-tree']
let g:scrollview_signs_on_startup = []

let mapleader = " "
lua << EOF
local function setup_plugin(name, config)
  local ok, plugin = pcall(require, name)
  if ok then
    plugin.setup(config or {})
  end
end

setup_plugin('mini.pairs')
setup_plugin('mini.surround')

local ok_bufferline, bufferline = pcall(require, 'bufferline')
if ok_bufferline then
  bufferline.setup({ options = {
    mode = 'buffers',
    separator_style = 'slant',
    always_show_bufferline = true,
    show_buffer_close_icons = true,
    show_close_icon = false,
    diagnostics = 'nvim_lsp',
    close_command = 'bdelete %d',
    right_mouse_command = 'bdelete %d',
  } })
  vim.keymap.set('n', '<Tab>', '<cmd>BufferLineCycleNext<CR>', { desc = 'Next buffer' })
  vim.keymap.set('n', '<S-Tab>', '<cmd>BufferLineCyclePrev<CR>', { desc = 'Previous buffer' })
  vim.keymap.set('n', '<leader>x', '<cmd>bdelete<CR>', { desc = 'Close buffer' })
  vim.keymap.set('n', '<leader>bp', '<cmd>BufferLineTogglePin<CR>', { desc = 'Toggle buffer pin' })
end

local ok_treesitter, treesitter = pcall(require, 'nvim-treesitter')
if ok_treesitter then
  treesitter.setup({})
  vim.treesitter.language.register('hcl', { 'hcl', 'terraform' })
  vim.api.nvim_create_autocmd('FileType', {
    pattern = { 'bash', 'c', 'cpp', 'hcl', 'lua', 'python', 'terraform', 'vim', 'vimdoc', 'yaml' },
    callback = function()
      pcall(vim.treesitter.start)
    end,
  })
end

local ok_telescope, builtin = pcall(require, 'telescope.builtin')
if ok_telescope then
  vim.keymap.set('n', '<leader>ff', builtin.find_files, { desc = 'Find files' })
  vim.keymap.set('n', '<leader>fg', builtin.live_grep, { desc = 'Search text' })
  vim.keymap.set('n', '<leader>fb', builtin.buffers, { desc = 'Find buffers' })
  vim.keymap.set('n', '<leader>fh', builtin.help_tags, { desc = 'Find help' })
end

local ok_neotree, neotree = pcall(require, 'neo-tree')
if ok_neotree then
  neotree.setup({ filesystem = { use_libuv_file_watcher = true } })
  -- Let :quit check for unsaved changes after closing the tree.
  vim.api.nvim_create_autocmd('QuitPre', {
    callback = function()
      local current = vim.api.nvim_get_current_win()
      local windows = vim.tbl_filter(function(win)
        return vim.api.nvim_win_get_config(win).relative == ''
      end, vim.api.nvim_tabpage_list_wins(0))
      if #windows == 2 and (windows[1] == current or windows[2] == current) then
        local other = windows[1] == current and windows[2] or windows[1]
        if vim.bo[vim.api.nvim_win_get_buf(other)].filetype == 'neo-tree' then
          vim.api.nvim_win_close(other, false)
        end
      end
    end,
  })
end

vim.diagnostic.config({ virtual_text = true, signs = true, underline = true })
vim.lsp.inlay_hint.enable(true)

vim.api.nvim_create_autocmd('LspAttach', {
  callback = function(args)
    local opts = { buffer = args.buf }
    local function map(lhs, rhs, desc)
      vim.keymap.set('n', lhs, rhs, vim.tbl_extend('force', opts, { desc = desc }))
    end

    map('gd', vim.lsp.buf.definition, 'Go to definition')
    map('gr', vim.lsp.buf.references, 'Show references')
    map('k', vim.lsp.buf.hover, 'Show documentation')
    map('<leader>rn', vim.lsp.buf.rename, 'Rename symbol')
    map('<leader>ca', vim.lsp.buf.code_action, 'Code action')
    map('<leader>f', function() vim.lsp.buf.format({ async = true }) end, 'Format buffer')
    map('[d', function() vim.diagnostic.jump({ count = -1, float = true }) end, 'Previous diagnostic')
    map(']d', function() vim.diagnostic.jump({ count = 1, float = true }) end, 'Next diagnostic')
    local client = vim.lsp.get_client_by_id(args.data.client_id)
    if client:supports_method('textDocument/inlayHint', args.buf) then
      map('q', function()
        local filter = { bufnr = args.buf }
        vim.lsp.inlay_hint.enable(not vim.lsp.inlay_hint.is_enabled(filter), filter)
      end, 'Toggle inlay hints')
    end
    vim.bo[args.buf].omnifunc = 'v:lua.vim.lsp.omnifunc'

    local function completion_key(menu_key, fallback)
      return function()
        return vim.fn.pumvisible() == 1 and menu_key or fallback
      end
    end
    local insert_opts = { buffer = args.buf, expr = true, silent = true }
    vim.keymap.set('i', '<Down>', completion_key('<C-n>', '<Down>'), insert_opts)
    vim.keymap.set('i', '<Up>', completion_key('<C-p>', '<Up>'), insert_opts)
    vim.keymap.set('i', '<CR>', completion_key('<C-y>', '<CR>'), insert_opts)
  end,
})

local servers = { 'basedpyright', 'clangd' }
local clangd = { cmd = { 'clangd', '--background-index', '--clang-tidy' } }

if vim.lsp.config and vim.lsp.enable then
  vim.lsp.config('clangd', clangd)
  vim.lsp.enable(servers)
else
  local ok_lsp, lspconfig = pcall(require, 'lspconfig')
  if ok_lsp then
    for _, server in ipairs(servers) do
      lspconfig[server].setup(server == 'clangd' and clangd or {})
    end
  end
end
EOF

nnoremap <leader>e :Neotree toggle<CR>
nnoremap <leader>lg :LazyGit<CR>
nnoremap <leader>t :tabedit<Space>
nnoremap <leader>tw :tabclose<CR>
nnoremap <leader>tn :tabnew<CR>
nnoremap <leader><C-Left> :tabprevious<CR>
nnoremap <leader><C-Right> :tabnext<CR>
nnoremap <leader>d "+d
xnoremap <leader>d "+d

let g:terraform_fmt_on_save = 1
let g:terraform_align = 1
autocmd BufRead,BufNewFile *.tf,*.tfvars set filetype=terraform
autocmd BufRead,BufNewFile *.hcl set filetype=hcl
autocmd BufRead,BufNewFile Chart.yaml,values.yaml,*.yaml,*.yml set filetype=yaml

colorscheme habamax
highlight Normal guifg=NONE ctermfg=NONE
highlight Identifier guifg=#BAB7AD
highlight Type guifg=#6AB0AF
highlight EditorText gui=bold cterm=bold
set winhighlight+=Normal:EditorText
lua << EOF
vim.api.nvim_set_hl(0, 'MatchParen', { fg = '#1C1C1C', bg = '#87AFAF', bold = true, underline = false })
vim.api.nvim_set_hl(0, 'Function', { fg = '#C18652' })
vim.api.nvim_set_hl(0, 'Number', { fg = '#F5C46B' })
vim.api.nvim_set_hl(0, '@type.builtin', { link = 'Type' })
vim.api.nvim_set_hl(0, 'WinSeparator', { fg = '#404040', bg = 'NONE' })
vim.api.nvim_set_hl(0, 'CodePunctuation', { fg = '#C7C7C7' })

local function update_git_branch()
  local file = vim.api.nvim_buf_get_name(0)
  if file == '' or vim.bo.buftype ~= '' then
    return
  end

  local dir = vim.fn.fnamemodify(file, ':h')
  local result = vim.fn.systemlist({ 'git', '-C', dir, 'branch', '--show-current' })
  vim.b.git_branch = vim.v.shell_error == 0 and (result[1] or '') or ''
  vim.cmd('redrawstatus')
end

vim.api.nvim_create_autocmd({ 'BufEnter', 'FocusGained', 'TermClose', 'BufWritePost', 'DirChanged' }, {
  callback = update_git_branch,
})

function _G.StatusBranch()
  local branch = vim.b.git_branch
  if not branch or branch == '' then
    return ''
  end
  return '   ' .. branch
end

vim.opt.laststatus = 3
vim.opt.cmdheight = 0
vim.opt.showmode = false
vim.opt.showcmd = false
vim.opt.ruler = false

local modes = {
  n = '',
  i = '-- INSERT --',
  v = '-- VISUAL --',
  V = '-- VISUAL LINE --',
  R = '-- REPLACE --',
  c = '-- COMMAND --',
  t = '-- TERMINAL --',
  ['\22'] = '-- VISUAL BLOCK --',
}

function _G.StatusMode()
  return modes[vim.api.nvim_get_mode().mode] or ''
end

vim.opt.statusline = table.concat({
  '%#MinimalStatus#',
  '%{v:lua.StatusMode()}',
  '%#MinimalGit#',
  '%{v:lua.StatusBranch()}',
  '%#MinimalStatus#',
  '%=',
  '%l/%L:%c',
})

vim.api.nvim_set_hl(0, 'StatusLine', { fg = '#C7C7C7', bg = '#1C1C1C' })
vim.api.nvim_set_hl(0, 'StatusLineNC', { fg = '#C7C7C7', bg = '#1C1C1C' })
vim.api.nvim_set_hl(0, 'MinimalStatus', { fg = '#C7C7C7', bg = '#1C1C1C' })
vim.api.nvim_set_hl(0, 'MinimalGit', { fg = '#87AFAF', bg = '#1C1C1C' })

vim.api.nvim_create_autocmd('ModeChanged', {
  callback = function()
    vim.cmd('redrawstatus')
  end,
})

local punctuation = vim.api.nvim_create_namespace('CodePunctuation')
vim.api.nvim_set_decoration_provider(punctuation, {
  on_win = function(_, _, buf)
    return vim.bo[buf].buftype == ''
  end,
  on_range = function(_, _, buf, first, start_col, last, end_col)
    local lines = vim.api.nvim_buf_get_lines(buf, first, last + (end_col > 0 and 1 or 0), false)
    for i, line in ipairs(lines) do
      local row = first + i - 1
      local from = row == first and start_col + 1 or 1
      local to = row == last and end_col or #line
      for col in line:sub(from, to):gmatch('()[(){};]') do
        local byte = from + col - 2
        vim.api.nvim_buf_set_extmark(buf, punctuation, row, byte, {
          end_col = byte + 1,
          hl_group = 'CodePunctuation',
          priority = vim.hl.priorities.treesitter + 1,
          ephemeral = true,
        })
      end
    end
  end,
})
EOF
