-- Rex config. Stowed to ~/.config/rex/init.lua.
-- Snapshot of app settings on 2026-12-18 (stored in macOS defaults, not synced):
--   themes.dark.palette   = merino-dark
--   themes.light.palette  = merino-light
--   interface style       = blendTheme
--   tab icon tint         = off
--   activity grouping     = priority

-- lazygit: floating popup over the focused pane's repo. Same key toggles it.
-- Minimize/restore keeps lazygit's state; quitting it (q) closes the float.
local LAZYGIT = "lazygit"
local LAZYGIT_BOUNDS = { 0.05, 0.05, 0.9, 0.9 }

local TERMINAL = "com.superlogical.terminal"

-- Foreground program's cwd, else the shell's, else the reported pwd.
local function block_cwd(block_id)
  local proc = rex.block.call(TERMINAL, "process", { block_id = block_id }) or {}
  local reported = rex.block.call(TERMINAL, "pwd", { block_id = block_id }) or {}
  return (proc.foreground or {}).cwd
    or (proc.ancestors and proc.ancestors[1] or {}).cwd
    or reported.pwd
end

local function find_lazygit_layer()
  local view = assert(rex.session.view{})
  for _, window in ipairs(view.windows) do
    for _, layer in ipairs(window.layers) do
      if layer.kind == "floating" then
        for _, block in ipairs(layer.blocks) do
          if block.label == LAZYGIT then return layer end
        end
      end
    end
  end
end

rex.action{
  name = "lazygit",
  title = "Lazygit",
  description = "Toggle a floating lazygit over the focused pane's repo",
  category = "Tools",
  run = function(ctx)
    local layer = find_lazygit_layer()
    if layer then
      local minimized = layer.state == "minimized"
      assert(rex.session.set_layer_state{
        layer_id = layer.layer_id,
        state = minimized and "normal" or "minimized",
        focus = minimized,
      })
      return
    end

    local dir = block_cwd(ctx.block_id)
    if not dir then error("lazygit: can't tell the focused pane's directory", 0) end
    local repo = rex.exec({ "git", "rev-parse", "--show-toplevel" }, { cwd = dir })
    if not (repo and repo.ok) then error("lazygit: not in a git repository: " .. dir, 0) end

    assert(rex.session.new_layer{
      bounds = LAZYGIT_BOUNDS,
      focus = true,
      layout = rex.layout.block{
        flavor = "com.superlogical.terminal.shell",
        label = LAZYGIT,
        options = { command = { "sh", "-c", 'XDG_CONFIG_HOME="$HOME/.config" exec lazygit' }, cwd = (repo.stdout:gsub("%s+$", "")) },
      },
    })
  end,
}

-- Finds the nvim socket of a running neorex whose first pane is one of the
-- given blocks, i.e. the neorex that belongs to this session. Prints it, or
-- exits 1. Rex starts every pane with its REX_BLOCK in the environment.
local FIND_NEOREX_SOCKET = [[
for pid in $(pgrep -f '/\.local/bin/neorex'); do
  env=$(ps eww -o command= -p "$pid" 2>/dev/null) || continue
  tmp=${env##* TMPDIR=}; tmp=${tmp%% *}
  for block in "$@"; do
    case " $env " in
      *" REX_BLOCK=$block "*)
        if [ -S "${tmp}neorex-$pid.nvim.sock" ]; then echo "${tmp}neorex-$pid.nvim.sock"; exit 0; fi ;;
    esac
  done
done
exit 1
]]

-- Ask the session's running neorex to open the file in a new split. neorex
-- turns the split into a Rex pane, so this is ~30ms instead of a cold start.
local function open_in_running_neorex(path, line)
  local view = assert(rex.session.view{})
  local blocks = {}
  for _, window in ipairs(view.windows) do
    for _, layer in ipairs(window.layers) do
      for _, block in ipairs(layer.blocks) do table.insert(blocks, block.block_id) end
    end
  end
  local argv = { "sh", "-c", FIND_NEOREX_SOCKET, "sh" }
  for _, id in ipairs(blocks) do table.insert(argv, id) end
  local found = rex.exec(argv)
  if not (found and found.ok) then return false end

  local expr = ("execute('vsplit +%d ' . fnameescape('%s'))"):format(line or 1, (path:gsub("'", "''")))
  local sent = rex.exec({
    "sh", "-c", 'PATH="/opt/homebrew/bin:$PATH" exec nvim --headless --server "$1" --remote-expr "$2"',
    "sh", (found.stdout:gsub("%s+$", "")), expr,
  })
  return sent ~= nil and sent.ok
end

-- Open a file in neorex: in the running one if this session has it, else a new
-- pane with a fresh neorex. Called from lazygit's os.edit:
--   rex do edit_file cwd=... file=... [line=N]
rex.action{
  name = "edit_file",
  title = "Edit File in neorex",
  category = "Tools",
  args = { cwd = "string", file = "string", line = "integer?" },
  run = function(_, args)
    -- Minimizing the float hands focus back to the pane under it.
    local layer = find_lazygit_layer()
    if layer and layer.state ~= "minimized" then
      assert(rex.session.set_layer_state{ layer_id = layer.layer_id, state = "minimized" })
    end

    local path = args.file:sub(1, 1) == "/" and args.file or (args.cwd .. "/" .. args.file)
    if open_in_running_neorex(path, args.line) then return end

    local argv = { os.getenv("HOME") .. "/.local/bin/neorex" }
    if args.line then table.insert(argv, "+" .. args.line) end
    table.insert(argv, path)

    assert(rex.session.new_split{
      direction = "horizontal",
      side = "after",
      focus = true,
      layout = rex.layout.block{
        flavor = "com.superlogical.terminal.shell",
        label = "nvim",
        options = { command = argv, cwd = args.cwd },
      },
    })
  end,
}

-- cmd+shift+g defaults to Go to Directory / Find Previous; lazygit takes it.
rex.unbind("cmd+shift+g")
rex.bind("cmd+shift+g", "lazygit")
