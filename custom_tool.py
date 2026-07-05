import subprocess
import os

def run_custom_search(username):
    print(f"\n[*] Initializing custom OSINT scan for handle: {username}")
    
    # We pass the --csv flag so your script can easily read the definitive results later
    command = ["sherlock", username, "--csv"]
    
    try:
        # Runs the command silently in the background
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if result.returncode == 0:
            print(f"[+] Scan complete for {username}.")
            
            # Look for the CSV file Sherlock automatically generates
            csv_filename = f"{username}.csv"
            if os.path.exists(csv_filename):
                print(f"[+] Results saved to local log: {csv_filename}")
                # You can add logic here to parse the CSV or forward it to a database
            else:
                print("[-] Scan finished, but output file was not found.")
        else:
            print(f"[-] Sherlock encountered an error: {result.stderr}")
            
    except Exception as e:
        print(f"[-] Failed to execute scan layer: {e}")

# This is where you connect it to your own command logic
if __name__ == "__main__":
    # Example: Simulating your custom command input interface
    user_input = input("custom-shell> ").strip()
    
    # If your command structure looks like: search <name>
    if user_input.startswith("search "):
        target = user_input.split(" ", 1)[1]
        run_custom_search(target)
    else:
        print("[-] Unknown command structure.")
