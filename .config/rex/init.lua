rex.bind("ctrl+b>w", "session.switch")
rex.bind("ctrl+b>ctrl+b", "pane.send_key", { key = "ctrl+b" })
rex.bind("ctrl+b>b", "client.sidebar.toggle")

rex.bind("ctrl+b>c", "client.tab.new")
rex.bind("ctrl+b>n", "client.tab.next")
rex.bind("ctrl+b>p", "client.tab.previous")
rex.bind("ctrl+b>,", "client.tab.rename")
rex.bind("ctrl+b>shift+x", "client.tab.close")

for index = 0, 9 do
	rex.bind("ctrl+b>" .. index, "client.tab.goto", { index = index + 1 })
end

rex.bind("ctrl+b>shift+5", "pane.split", { direction = "right" })
rex.bind("ctrl+b>shift+'", "pane.split", { direction = "down" })
rex.bind("ctrl+b>h", "pane.focus", { direction = "left" })
rex.bind("ctrl+b>l", "pane.focus", { direction = "right" })
rex.bind("ctrl+b>k", "pane.focus", { direction = "up" })
rex.bind("ctrl+b>j", "pane.focus", { direction = "down" })
rex.bind("ctrl+b>f", "pane.zoom")
rex.bind("ctrl+b>x", "pane.close")

for _, direction in ipairs({ "left", "right", "up", "down" }) do
	rex.bind("ctrl+b>ctrl+" .. direction, "pane.resize", { direction = direction, amount = 1 })
	rex.bind("ctrl+b>alt+" .. direction, "pane.resize", { direction = direction, amount = 5 })
end

rex.bind("ctrl+b>shift+4", "session.rename")
rex.bind("ctrl+b>shift+9", "session.previous")
rex.bind("ctrl+b>shift+0", "session.next")
rex.bind("ctrl+b>[", "pane.copy_mode.enter")
rex.bind("ctrl+b>]", "pane.paste")
