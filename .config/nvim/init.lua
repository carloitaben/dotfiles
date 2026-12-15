-- Show absolute line numbers in the current window.
vim.o.number          = true
-- Show relative line numbers to make motion counts easier.
vim.o.relativenumber  = true
-- Always reserve space for signs like diagnostics and git markers.
vim.o.signcolumn      = "yes"

-- Default hybrid number+relativenumber rendering left-aligns the current
-- (absolute) line number while every other (relative) line number is
-- right-aligned -- that mismatch is the "offset" wobble. Zero-pad every
-- number to the same width instead: it's naturally right-aligned (fixed
-- width) and gives the Zed-style "01" look, current line included.
function _G.dotfiles_statuscolumn()
    local width = math.max(2, #tostring(vim.api.nvim_buf_line_count(0)))
    if vim.v.virtnum ~= 0 then return "%s" .. string.rep(" ", width) .. " " end

    local is_current = vim.v.relnum == 0
    local num = string.format("%0" .. width .. "d", is_current and vim.v.lnum or vim.v.relnum)
    local hl = is_current and "CursorLineNr" or "LineNr"
    return "%s%#" .. hl .. "#" .. num .. " %*"
end
vim.o.statuscolumn = "%!v:lua.dotfiles_statuscolumn()"
-- Keep long lines on a single row instead of wrapping them.
vim.o.wrap            = false
-- Use 2 spaces when pressing Tab while editing.
vim.o.softtabstop     = 2
-- Display a tab character as 2 spaces wide.
vim.o.tabstop         = 2
-- Indent and outdent by 2 spaces.
vim.o.shiftwidth      = 2
-- Copy indentation from the current line when starting a new one.
vim.o.smartindent     = true
-- Insert spaces instead of literal tab characters.
vim.o.expandtab       = true
-- Enable mouse support in all modes.
vim.o.mouse           = 'a'
-- Hide the default mode label because the statusline can show it instead.
vim.o.showmode        = false
-- Keep 10 lines visible above and below the cursor while scrolling.
vim.o.scrolloff       = 10
-- Keep 10 columns visible to the left and right when scrolling sideways.
vim.opt.sidescrolloff = 10

-- Disable backups as they just get in the way
vim.opt.backup        = false
-- Do not keep a backup file while writing changes.
vim.opt.writebackup   = false

-- Disable swap files for buffers.
vim.o.swapfile        = false

-- Persist undo history across editing sessions.
vim.o.undofile        = true

-- Animate scrolling a bit more smoothly.
vim.o.smoothscroll    = true

-- Yank/delete/paste also go through the system clipboard.
vim.o.clipboard       = 'unnamedplus'

-- Hide the command line when it is not needed.
vim.o.cmdheight       = 0

-- Preselect the first completion item without inserting it automatically.
-- `fuzzy` makes mini.completion's default filter/sort use matchfuzzy()
-- (subsequence matching) instead of prefix-only, so e.g. "txt-b" matches
-- "text-blue".
vim.o.completeopt     = 'noinsert,menuone,popup,fuzzy'


-- Limit the height of popups
vim.o.pumheight = 5


-- Preview substitutions live
vim.o.inccommand     = 'split'

-- Build folds based on indentation levels.
vim.o.foldmethod     = 'indent'
-- Start with all folds opened.
vim.o.foldenable     = false

-- Case-insensitive searching unless \C or one or more capital letters in the
-- search term
vim.o.ignorecase     = true
-- Make searches case-sensitive when the pattern includes uppercase letters.
vim.o.smartcase      = true

-- Open vertical splits to the right of the current window.
vim.o.splitright     = true
-- Open horizontal splits below the current window.
vim.o.splitbelow     = true

-- Also highlight matching <> pairs (on top of the default (){}[]).
vim.opt.matchpairs:append('<:>')

-- Use Space as the main leader key for custom mappings.
vim.g.mapleader      = " "
-- Use Space as the local leader key for buffer-local mappings.
vim.g.maplocalleader = " "
-- Tell plugins that Nerd Font icons are available.
vim.g.have_nerd_font = true

-- Use a single-line border around floating windows.
vim.o.winborder      = "single"

-- H/L switch tabs in normal mode (prev/next), like gT/gt.
vim.keymap.set('n', 'H', 'gT', { desc = 'Previous tab' })
vim.keymap.set('n', 'L', 'gt', { desc = 'Next tab' })

-- Native multicursor (see :help multicursor), ported from Zed's keymaps.
local function mc(lhs, rhs, desc)
  vim.keymap.set('n', lhs, rhs, { remap = true, desc = '[Zed] Multicursor: ' .. desc })
end

-- Add cursor at current match, jump to next/prev match (SelectNext/SelectPrevious).
mc('<D-d>', '1Q*', 'add next match')
mc('<D-C-d>', '1Q#', 'add previous match')
mc('gl', '1Q*', 'add next match')
mc('gL', '1Q#', 'add previous match')
-- Skip match: move primary cursor without adding (SelectNext replace_newest).
mc('<D-k><D-d>', '*', 'skip to next match')
mc('<D-k><D-C-d>', '#', 'skip to previous match')
mc('g>', '*', 'skip to next match')
mc('g<', '#', 'skip to previous match')
-- Cursor on every match (SelectAllMatches).
mc('<D-S-l>', 'zq*', 'all matches')
mc('<D-F2>', 'zq*', 'all matches')
mc('ga', 'zq*', 'all matches')
-- Add cursor above/below (AddSelectionAbove/Below).
mc('<D-C-p>', '1Qk', 'add above')
mc('<D-C-n>', '1Qj', 'add below')
mc('<D-M-Up>', '1Qk', 'add above')
mc('<D-M-Down>', '1Qj', 'add below')
