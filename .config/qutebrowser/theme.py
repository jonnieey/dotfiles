# themes.py - Select and apply a theme
from custom_themes import THEMES

# ============================================================
# CHANGE THIS VARIABLE TO SWITCH THEMES
# ============================================================
theme_name = "one-dark-pro"   # Must match a key in THEMES

# ============================================================
# Apply the selected theme
# ============================================================
try:
    theme = THEMES[theme_name]
except KeyError:
    print(f"Theme '{theme_name}' not found. Available: {list(THEMES.keys())}")
    raise

# ---- COMPLETION ----
c.colors.completion.fg = theme["completion_fg"]
c.colors.completion.odd.bg = theme["completion_odd_bg"]
c.colors.completion.even.bg = theme["completion_even_bg"]
c.colors.completion.category.fg = theme["completion_category_fg"]
c.colors.completion.category.bg = theme["completion_category_bg"]
c.colors.completion.category.border.top = theme["completion_category_border_top"]
c.colors.completion.category.border.bottom = theme["completion_category_border_bottom"]
c.colors.completion.item.selected.fg = theme["completion_item_selected_fg"]
c.colors.completion.item.selected.bg = theme["completion_item_selected_bg"]
c.colors.completion.item.selected.border.top = theme["completion_item_selected_border_top"]
c.colors.completion.item.selected.border.bottom = theme["completion_item_selected_border_bottom"]
c.colors.completion.item.selected.match.fg = theme["completion_item_selected_match_fg"]
c.colors.completion.match.fg = theme["completion_match_fg"]
c.colors.completion.scrollbar.fg = theme["completion_scrollbar_fg"]
c.colors.completion.scrollbar.bg = theme["completion_scrollbar_bg"]

# ---- CONTEXT MENU ----
c.colors.contextmenu.disabled.bg = theme["contextmenu_disabled_bg"]
c.colors.contextmenu.disabled.fg = theme["contextmenu_disabled_fg"]
c.colors.contextmenu.menu.bg = theme["contextmenu_menu_bg"]
c.colors.contextmenu.menu.fg = theme["contextmenu_menu_fg"]
c.colors.contextmenu.selected.bg = theme["contextmenu_selected_bg"]
c.colors.contextmenu.selected.fg = theme["contextmenu_selected_fg"]

# ---- DOWNLOADS ----
c.colors.downloads.bar.bg = theme["downloads_bar_bg"]
c.colors.downloads.start.fg = theme["downloads_start_fg"]
c.colors.downloads.start.bg = theme["downloads_start_bg"]
c.colors.downloads.stop.fg = theme["downloads_stop_fg"]
c.colors.downloads.stop.bg = theme["downloads_stop_bg"]
c.colors.downloads.error.fg = theme["downloads_error_fg"]

# ---- HINTS ----
c.colors.hints.fg = theme["hints_fg"]
c.colors.hints.bg = theme["hints_bg"]
c.colors.hints.match.fg = theme["hints_match_fg"]

# ---- KEYHINT ----
c.colors.keyhint.fg = theme["keyhint_fg"]
c.colors.keyhint.suffix.fg = theme["keyhint_suffix_fg"]
c.colors.keyhint.bg = theme["keyhint_bg"]

# ---- MESSAGES ----
c.colors.messages.error.fg = theme["messages_error_fg"]
c.colors.messages.error.bg = theme["messages_error_bg"]
c.colors.messages.error.border = theme["messages_error_border"]
c.colors.messages.warning.fg = theme["messages_warning_fg"]
c.colors.messages.warning.bg = theme["messages_warning_bg"]
c.colors.messages.warning.border = theme["messages_warning_border"]
c.colors.messages.info.fg = theme["messages_info_fg"]
c.colors.messages.info.bg = theme["messages_info_bg"]
c.colors.messages.info.border = theme["messages_info_border"]

# ---- PROMPTS ----
c.colors.prompts.fg = theme["prompts_fg"]
c.colors.prompts.border = theme["prompts_border"]
c.colors.prompts.bg = theme["prompts_bg"]
c.colors.prompts.selected.bg = theme["prompts_selected_bg"]
c.colors.prompts.selected.fg = theme["prompts_selected_fg"]

# ---- STATUSBAR ----
c.colors.statusbar.normal.fg = theme["statusbar_normal_fg"]
c.colors.statusbar.normal.bg = theme["statusbar_normal_bg"]
c.colors.statusbar.insert.fg = theme["statusbar_insert_fg"]
c.colors.statusbar.insert.bg = theme["statusbar_insert_bg"]
c.colors.statusbar.passthrough.fg = theme["statusbar_passthrough_fg"]
c.colors.statusbar.passthrough.bg = theme["statusbar_passthrough_bg"]
c.colors.statusbar.private.fg = theme["statusbar_private_fg"]
c.colors.statusbar.private.bg = theme["statusbar_private_bg"]
c.colors.statusbar.command.fg = theme["statusbar_command_fg"]
c.colors.statusbar.command.bg = theme["statusbar_command_bg"]
c.colors.statusbar.command.private.fg = theme["statusbar_command_private_fg"]
c.colors.statusbar.command.private.bg = theme["statusbar_command_private_bg"]
c.colors.statusbar.caret.fg = theme["statusbar_caret_fg"]
c.colors.statusbar.caret.bg = theme["statusbar_caret_bg"]
c.colors.statusbar.caret.selection.fg = theme["statusbar_caret_selection_fg"]
c.colors.statusbar.caret.selection.bg = theme["statusbar_caret_selection_bg"]
c.colors.statusbar.progress.bg = theme["statusbar_progress_bg"]
c.colors.statusbar.url.fg = theme["statusbar_url_fg"]
c.colors.statusbar.url.error.fg = theme["statusbar_url_error_fg"]
c.colors.statusbar.url.hover.fg = theme["statusbar_url_hover_fg"]
c.colors.statusbar.url.success.http.fg = theme["statusbar_url_success_http_fg"]
c.colors.statusbar.url.success.https.fg = theme["statusbar_url_success_https_fg"]
c.colors.statusbar.url.warn.fg = theme["statusbar_url_warn_fg"]

# ---- TABS ----
c.colors.tabs.bar.bg = theme["tabs_bar_bg"]
c.colors.tabs.indicator.start = theme["tabs_indicator_start"]
c.colors.tabs.indicator.stop = theme["tabs_indicator_stop"]
c.colors.tabs.indicator.error = theme["tabs_indicator_error"]
c.colors.tabs.odd.fg = theme["tabs_odd_fg"]
c.colors.tabs.odd.bg = theme["tabs_odd_bg"]
c.colors.tabs.even.fg = theme["tabs_even_fg"]
c.colors.tabs.even.bg = theme["tabs_even_bg"]
c.colors.tabs.pinned.even.bg = theme["tabs_pinned_even_bg"]
c.colors.tabs.pinned.even.fg = theme["tabs_pinned_even_fg"]
c.colors.tabs.pinned.odd.bg = theme["tabs_pinned_odd_bg"]
c.colors.tabs.pinned.odd.fg = theme["tabs_pinned_odd_fg"]
c.colors.tabs.pinned.selected.even.bg = theme["tabs_pinned_selected_even_bg"]
c.colors.tabs.pinned.selected.even.fg = theme["tabs_pinned_selected_even_fg"]
c.colors.tabs.pinned.selected.odd.bg = theme["tabs_pinned_selected_odd_bg"]
c.colors.tabs.pinned.selected.odd.fg = theme["tabs_pinned_selected_odd_fg"]
c.colors.tabs.selected.odd.fg = theme["tabs_selected_odd_fg"]
c.colors.tabs.selected.odd.bg = theme["tabs_selected_odd_bg"]
c.colors.tabs.selected.even.fg = theme["tabs_selected_even_fg"]
c.colors.tabs.selected.even.bg = theme["tabs_selected_even_bg"]

# Optional webpage background (uncomment if needed)
# c.colors.webpage.bg = theme.get("webpage_bg")   # Add "webpage_bg" to theme dict if used
