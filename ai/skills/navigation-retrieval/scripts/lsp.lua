local action, path, row, col = unpack(arg)
local function fail(message)
  io.stderr:write(message .. "\n")
  vim.cmd.cquit()
end

row, col = tonumber(row), tonumber(col)
if (action ~= "definition" and action ~= "references") or not path
    or not row or not col or row < 1 or col < 1 or row % 1 ~= 0 or col % 1 ~= 0 then
  fail("Usage: lsp.lua definition|references FILE LINE BYTE_COLUMN (1-based)")
end

local root, file = vim.uv.cwd(), vim.uv.fs_realpath(path)
local stat = file and vim.uv.fs_stat(file)
if not stat or stat.type ~= "file" or not vim.fs.relpath(root, file) then
  fail("Choose a regular file within the current project directory")
end

vim.o.modeline = false
local buf = vim.fn.bufadd(file)
vim.fn.bufload(buf)
local ft = vim.filetype.match({ filename = file, buf = buf })
local clangd = { "clangd", "--background-index=false", "--log=error" }
local cmd = ({
  sh = { "bash-language-server", "start" },
  python = { "basedpyright-langserver", "--stdio" },
  c = clangd,
  cpp = clangd,
  sql = { "sqllens-language-server", "--stdio" },
})[ft]
if not cmd or vim.fn.executable(cmd[1]) == 0 then
  fail(cmd and ("Missing server: " .. cmd[1]) or "No server configured for this file type")
end

if row > vim.api.nvim_buf_line_count(buf) then fail("Position is outside the file") end
local text = vim.api.nvim_buf_get_lines(buf, row - 1, row, true)[1]
if col > #text then fail("Position is outside the file") end
vim.bo[buf].filetype = ft
local capabilities = vim.lsp.protocol.make_client_capabilities()
-- Bash must finish configuring before the one-shot request arrives.
if ft == "sh" then capabilities.workspace.configuration = false end
local id = vim.lsp.start({
  name = cmd[1], cmd = cmd, root_dir = root, cmd_cwd = root,
  capabilities = capabilities,
  init_options = ft == "sh" and { backgroundAnalysisMaxFiles = 0 } or nil,
  cmd_env = ft == "sql" and { SQLLENS_NO_PLUGINS = "1", SQLLENS_TRACE_SYNC = "" } or nil,
  handlers = {
    ["workspace/applyEdit"] = function() return { applied = false } end,
    ["window/showDocument"] = function() return { success = false } end,
  },
}, { bufnr = buf })
if not id then fail("Could not start " .. cmd[1]) end
local client = vim.lsp.get_client_by_id(id)
if not vim.wait(10000, function() return client.initialized or client:is_stopped() end) or not client.initialized then
  client:stop(true)
  fail("Server did not initialize: " .. cmd[1])
end

local params = {
  textDocument = { uri = vim.uri_from_fname(file) },
  position = { line = row - 1, character = vim.str_utfindex(text, client.offset_encoding, col - 1) },
  context = action == "references" and { includeDeclaration = false } or nil,
}
local reply, err = client:request_sync("textDocument/" .. action, params, 10000, buf)
client:stop()
if not vim.wait(500, function() return client:is_stopped() end) then client:stop(true) end
if not reply or reply.err then fail((reply and reply.err.message) or err or "LSP request failed") end

local result = type(reply.result) == "table" and reply.result or {}
local locations = vim.islist(result) and result or { result }
local count = 0
for _, loc in ipairs(locations) do
  local uri, range = loc.uri or loc.targetUri, loc.range or loc.targetSelectionRange
  if uri and uri:sub(1, 7) == "file://" and range then
    count = count + 1
    if count > 20 then io.write("More locations omitted\n"); break end
    io.write(vim.fn.strtrans(vim.uri_to_fname(uri)), ":", range.start.line + 1, "\n")
  end
end
if count == 0 then io.write("No locations returned\n") end
