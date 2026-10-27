return {
  {
    dir = '/home/sato/.IT/linux/ledger/rustledger',
    ft = { 'beancount' },
    opts = {
      bin = 'rledger',
      main_file = vim.fn.expand '~/Documents/Finances/main.beancount',
      output_target = 'location',
      format_on_save = false,
      maps = true,
      maps_prefix = '<leader>r',
    },
    config = function(_, opts)
      require('rustledger').setup(opts)
    end,
  },
}
