# Arduino CLI completion script for Nushell
# Source this in your config.nu: source /path/to/arduino_cli_completions.nu

# Define the completion function for arduino-cli
def "nu-complete arduino-cli" [spans: list<string>] {
    # Only process if the first span is arduino-cli
    if ($spans | is-empty) or ($spans | first) != "arduino-cli" {
        return []
    }

    # Get arguments after the command name
    let args = ($spans | skip 1)

    # Call arduino-cli's completion mechanism
    let result = (^arduino-cli __complete ...$args | complete)

    if $result.exit_code == 0 {
        # Parse output: completions are separated by newlines
        # The directive is at the end after a colon (e.g., "completion1\ncompletion2\n:16")
        let lines = $result.stdout | lines

        # Filter out empty lines and directive lines (starting with colon)
        # Split on tab and take only the first part (the completion value)
        $lines | where not ($it | is-empty) | where not ($it | str starts-with ":") | each {|line| $line | split column "\t" | get column1 | get 0}
    } else {
        []
    }
}

@complete "nu-complete arduino-cli"  
extern "arduino-cli" [...args]

