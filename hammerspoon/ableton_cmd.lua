--[[
Hammerspoon Integration for ableton-cmd

This provides a quick input prompt (Spotlight/Alfred style) to send commands
to Ableton Live via the ableton-cmd server.

Installation:
1. Make sure ableton-cmd server is running (python main.py)
2. Copy this file to ~/.hammerspoon/
3. Add to ~/.hammerspoon/init.lua:
   require("ableton_cmd")
4. Reload Hammerspoon config

Usage:
- Focus Ableton Live
- Press ':' (colon) to show the command palette
- Type a command and press Enter

Available commands:
- play, stop, pause
- tempo <bpm>  (e.g., "tempo 120")
- status
- help
]]
--

local obj = {}
local socket = require("hs.socket")

-- Configuration
local config = {
	host = "localhost",
	port = 9878,
	hotkey_mods = { "Shift" }, -- No modifiers, just the key
	hotkey_key = ".", -- Semicolon (easier than : which needs shift)
	chooser_width = 40, -- percentage of screen width
}

-- State
local request_id = 0
local pending_requests = {}
local client = nil
local chooser = nil

-- Command definitions for the chooser
local commands = {
	{ text = "Play", subText = "Start playback", method = "transport.play" },
	{ text = "Stop", subText = "Stop playback", method = "transport.stop" },
	{ text = "Toggle Play/Stop", subText = "Toggle playback", method = "transport.toggle_play" },
	{ text = "Get Tempo", subText = "Show current tempo", method = "transport.get_tempo" },
	{ text = "Get Status", subText = "Show transport status", method = "transport.get_state" },
	{
		text = "Set Tempo to 120",
		subText = "Change tempo to 120 BPM",
		method = "transport.set_tempo",
		params = { tempo = 120 },
	},
	{
		text = "Set Tempo to 140",
		subText = "Change tempo to 140 BPM",
		method = "transport.set_tempo",
		params = { tempo = 140 },
	},
	{ text = "Ping", subText = "Test connection", method = "system.ping" },
}

-- Connect to ableton-cmd server
function obj:connect()
	if client and client:connected() then
		return true
	end

	client = socket.new()

	client:setCallback(function(sock, data, tag)
		if data then
			self:handleResponse(data)
		end
	end)

	local success = client:connect(config.host, config.port)

	if not success then
		hs.notify
			.new({
				title = "ableton-cmd",
				informativeText = "Failed to connect to server. Is it running?",
				withdrawAfter = 3,
			})
			:send()
		return false
	end

	return true
end

-- Send JSON-RPC request
function obj:sendRequest(method, params)
	if not self:connect() then
		return
	end

	request_id = request_id + 1

	local request = {
		jsonrpc = "2.0",
		method = method,
		params = params or {},
		id = request_id,
	}

	local json = hs.json.encode(request)
	pending_requests[request_id] = method

	client:write(json .. "\n")
end

-- Handle JSON-RPC response
function obj:handleResponse(data)
	local response = hs.json.decode(data)

	if not response then
		return
	end

	local method = pending_requests[response.id]
	pending_requests[response.id] = nil

	if response.error then
		hs.notify
			.new({
				title = "ableton-cmd Error",
				informativeText = response.error.message,
				withdrawAfter = 3,
			})
			:send()
		return
	end

	local result = response.result
	local message = ""

	-- Format the result nicely
	if method == "transport.get_tempo" then
		message = string.format("Tempo: %.1f BPM", result.tempo)
	elseif method == "transport.get_state" then
		local status = result.playing and "Playing" or "Stopped"
		message = string.format("%s | Tempo: %.1f BPM | Time: %.2fs", status, result.tempo, result.current_song_time)
	elseif method == "transport.play" then
		message = "▶ Playing"
	elseif method == "transport.stop" then
		message = "■ Stopped"
	elseif method == "transport.toggle_play" then
		message = result.status == "playing" and "▶ Playing" or "■ Stopped"
	elseif method == "transport.set_tempo" then
		message = string.format("Tempo set to %.1f BPM", result.tempo)
	elseif method == "system.ping" then
		message = "✓ Connection OK"
	else
		message = hs.json.encode(result)
	end

	hs.notify
		.new({
			title = "ableton-cmd",
			informativeText = message,
			withdrawAfter = 2,
		})
		:send()
end

-- Parse custom commands (e.g., "tempo 140")
function obj:parseCustomCommand(input)
	input = input:lower():gsub("^%s*(.-)%s*$", "%1") -- trim whitespace

	-- Tempo command: "tempo 140"
	local tempo = input:match("^tempo%s+(%d+%.?%d*)$")
	if tempo then
		return "transport.set_tempo", { tempo = tonumber(tempo) }
	end

	-- Play command
	if input == "play" or input == "p" then
		return "transport.play", {}
	end

	-- Stop command
	if input == "stop" or input == "s" then
		return "transport.stop", {}
	end

	-- Toggle command
	if input == "toggle" or input == "t" or input == "pause" then
		return "transport.toggle_play", {}
	end

	-- Status command
	if input == "status" or input == "stat" then
		return "transport.get_state", {}
	end

	-- Tempo query
	if input == "tempo" or input == "bpm" then
		return "transport.get_tempo", {}
	end

	-- Ping
	if input == "ping" then
		return "system.ping", {}
	end

	return nil, nil
end

-- Show command chooser
function obj:showChooser()
	if not chooser then
		chooser = hs.chooser.new(function(choice)
			if not choice then
				return
			end

			if choice.custom then
				-- Custom text input
				local method, params = self:parseCustomCommand(choice.text)
				if method then
					self:sendRequest(method, params)
				else
					hs.notify
						.new({
							title = "ableton-cmd",
							informativeText = "Unknown command: " .. choice.text,
							withdrawAfter = 2,
						})
						:send()
				end
			else
				-- Predefined command
				self:sendRequest(choice.method, choice.params)
			end
		end)

		chooser:queryChangedCallback(function(query)
			if query and query ~= "" then
				-- Add custom command option at the top
				local choices = {
					{
						text = query,
						subText = "Execute custom command",
						custom = true,
					},
				}

				-- Filter predefined commands
				for _, cmd in ipairs(commands) do
					if
						cmd.text:lower():find(query:lower(), 1, true)
						or cmd.subText:lower():find(query:lower(), 1, true)
					then
						table.insert(choices, cmd)
					end
				end

				chooser:choices(choices)
			else
				chooser:choices(commands)
			end
		end)

		chooser:rows(8)
		chooser:width(config.chooser_width)
		chooser:searchSubText(true)
	end

	chooser:choices(commands)
	chooser:show()
end

-- Check if Ableton Live is the frontmost application
function obj:isAbletonFocused()
	local app = hs.application.frontmostApplication()
	if not app then
		return false
	end

	local name = app:name()
	-- Match both "Ableton Live" and versioned names like "Ableton Live 12"
	return name and (name:match("^Ableton Live") or name:match("^Live"))
end

-- Setup hotkey
function obj:init()
	hs.hotkey.bind(config.hotkey_mods, config.hotkey_key, function()
		-- Only show chooser if Ableton Live is focused
		if obj:isAbletonFocused() then
			obj:showChooser()
		end
	end)

	hs.notify
		.new({
			title = "ableton-cmd",
			informativeText = "Loaded! Press ':' when Ableton is focused",
			withdrawAfter = 2,
		})
		:send()

	return self
end

-- Initialize
obj:init()

return obj
