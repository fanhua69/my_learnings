on open location theURL
	set helperScript to (POSIX path of (path to home folder)) & "Applications/DashboardHelper.app/Contents/Resources/helper.sh"
	do shell script "/bin/zsh " & quoted form of helperScript & " " & quoted form of theURL
end open location

on run
	-- 双击打开时什么都不做，只是登记链接
end run
