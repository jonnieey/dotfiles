-- Add to your Neovim config
local lspconfig = require 'lspconfig'
local configs = require 'lspconfig.configs'

-- Register rledger-lsp if not already defined
if not configs.rledger then
  configs.rledger = {
    default_config = {
      cmd = { 'rledger-lsp' },
      filetypes = { 'beancount' },
      root_dir = function(fname)
        return vim.fs.root(fname, { '.git', 'main.beancount' })
      end,
      settings = {},
    },
  }
end

local capabilities = vim.lsp.protocol.make_client_capabilities()
local ok, cmp_cap = pcall(require, 'cmp_nvim_lsp')
if ok then
  capabilities = cmp_cap.default_capabilities(capabilities)
end

lspconfig.rledger.setup {
  capabilities = capabilities,
  on_new_config = function(new_config, new_root_dir)
    new_config.init_options = new_config.init_options or {}
    if new_root_dir then
      local main = vim.fn.glob(new_root_dir .. '/main.beancount')
      if main ~= '' then
        new_config.init_options.journal_file = main
      end
    end
    new_config.init_options.bean_check = { method = 'python-embedded' }
  end,
  on_attach = function(client)
    client.server_capabilities.semanticTokensProvider = nil
    client.server_capabilities.inlayHintProvider = nil
    client.server_capabilities.foldingRangeProvider = nil
    client.server_capabilities.workspaceSymbolProvider = nil
    client.server_capabilities.renameProvider = nil
  end,
}
