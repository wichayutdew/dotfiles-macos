local leader = "ctrl+b"

for _, key in ipairs({
	"ctrl+tab",
	"ctrl+shift+tab",
	"ctrl+shift+up",
	"ctrl+shift+down",
	"cmd+,",
	"cmd+-",
	"cmd+.",
	"cmd+/",
	"cmd+=",
	"cmd+[",
	"cmd+]",
	"cmd+backspace",
	"cmd+d",
	"cmd+down",
	"cmd+end",
	"cmd+enter",
	"cmd+f",
	"cmd+g",
	"cmd+home",
	"cmd+left",
	"cmd+n",
	"cmd+p",
	"cmd+pagedown",
	"cmd+pageup",
	"cmd+r",
	"cmd+right",
	"cmd+t",
	"cmd+up",
	"cmd+w",
	"cmd+y",
	"shift+cmd+,",
	"shift+cmd+.",
	"shift+cmd+=",
	"shift+cmd+[",
	"shift+cmd+]",
	"shift+cmd+c",
	"shift+cmd+d",
	"shift+cmd+down",
	"shift+cmd+enter",
	"shift+cmd+g",
	"shift+cmd+left",
	"shift+cmd+n",
	"shift+cmd+right",
	"shift+cmd+s",
	"shift+cmd+t",
	"shift+cmd+u",
	"shift+cmd+up",
	"shift+cmd+w",
	"alt+cmd+[",
	"alt+cmd+]",
	"alt+cmd+down",
	"alt+cmd+enter",
	"alt+cmd+f",
	"alt+cmd+left",
	"alt+cmd+m",
	"alt+cmd+n",
	"alt+cmd+right",
	"alt+cmd+t",
	"alt+cmd+u",
	"alt+cmd+up",
	"alt+cmd+w",
	"alt+left",
	"alt+right",
	"alt+shift+cmd+down",
	"alt+shift+cmd+enter",
	"alt+shift+cmd+left",
	"alt+shift+cmd+right",
	"alt+shift+cmd+t",
	"alt+shift+cmd+u",
	"alt+shift+cmd+up",
	"ctrl+cmd+f",
	"ctrl+cmd+i",
}) do
	rex.unbind(key)
end

for index = 0, 9 do
	rex.unbind("cmd+[Digit" .. index .. "]")
end

rex.bind(leader .. ">ctrl+b", "pane.send_key", { key = "ctrl+b" })

rex.bind(leader .. ">w", "session.switch")
rex.bind(leader .. ">s", "session.switch")
rex.bind(leader .. ">shift+c", "session.new")
rex.bind(leader .. ">shift+4", "session.rename")
rex.bind(leader .. ">shift+9", "session.previous")
rex.bind(leader .. ">shift+0", "session.next")

rex.bind(leader .. ">c", "client.tab.new")
rex.bind(leader .. ">n", "client.tab.next")
rex.bind(leader .. ">p", "client.tab.previous")
rex.bind(leader .. ">,", "client.tab.rename")
rex.bind(leader .. ">x", "client.tab.close")

for index = 0, 9 do
	rex.bind(leader .. ">" .. index, "client.tab.goto", { index = index + 1 })
end

rex.bind(leader .. ">shift+5", "pane.split", { direction = "right" })
rex.bind(leader .. ">shift+'", "pane.split", { direction = "down" })
rex.bind(leader .. ">h", "pane.focus", { direction = "left" })
rex.bind(leader .. ">l", "pane.focus", { direction = "right" })
rex.bind(leader .. ">k", "pane.focus", { direction = "up" })
rex.bind(leader .. ">j", "pane.focus", { direction = "down" })
rex.bind(leader .. ">f", "pane.zoom")
rex.bind(leader .. ">z", "pane.zoom")
rex.bind(leader .. ">x", "pane.close")
rex.bind(leader .. ">space", "pane.balance")
rex.bind(leader .. ">b", "client.sidebar.toggle")

for _, direction in ipairs({ "left", "right", "up", "down" }) do
	rex.bind(leader .. ">ctrl+" .. direction, "pane.resize", { direction = direction, amount = 1 })
	rex.bind(leader .. ">alt+" .. direction, "pane.resize", { direction = direction, amount = 5 })
end

rex.bind(leader .. ">[", "pane.copy_mode.enter")
rex.bind(leader .. ">]", "pane.paste")

rex.bind(leader .. ">shift+;", "client.palette.toggle")
rex.bind(leader .. ">shift+/", "client.palette.toggle")
rex.bind(leader .. ">shift+r", "client.config.reload")

rex.mode("resize", { exclusive = true })
rex.bind(leader .. ">r", "client.mode.enter", { name = "resize" })

for key, direction in pairs({ h = "left", j = "down", k = "up", l = "right" }) do
	rex.bind("resize/" .. key, "pane.resize", { direction = direction, amount = 1 })
	rex.bind("resize/shift+" .. key, "pane.resize", { direction = direction, amount = 5 })
end

rex.bind("resize/=", "pane.balance")
rex.bind("resize/enter", "client.mode.exit")
rex.bind("resize/escape", "client.mode.exit")
rex.bind("resize/q", "client.mode.exit")
