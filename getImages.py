import json
import os


def count_files_by_character(root_dir):
    """
    Counts the number of files for each character in a given directory structure.

    Args:
        root_dir (str): The path to the root directory containing the character folders.

    Returns:
        dict: A dictionary where keys are character names and values are the file counts.
              Returns an empty dictionary if the root directory does not exist.
    """
    if not os.path.isdir(root_dir):
        print(f"Error: The directory '{root_dir}' does not exist.")
        return {}

    file_counts = {}

    # Iterate through the main group folders (e.g., '25', 'ln', 'mmj', etc.)
    for group_folder in os.listdir(root_dir):
        group_path = os.path.join(root_dir, group_folder)
        if os.path.isdir(group_path):
            # Iterate through the character folders within each group
            for character_folder in os.listdir(group_path):
                character_path = os.path.join(group_path, character_folder)
                if os.path.isdir(character_path):
                    # Count the files inside each character folder
                    count = len(
                        [
                            f
                            for f in os.listdir(character_path)
                            if os.path.isfile(os.path.join(character_path, f))
                        ]
                    )
                    file_counts[character_folder] = count

    return file_counts


# Example usage with the provided directory structure
root_directory_path = "D:\\code\\python\\pjsk_sticker\\assets\\pjsk_sticker"
character_file_counts = count_files_by_character(root_directory_path)

# Output to a json file
with open("character_stickers.json", "w") as f:
    json.dump(character_file_counts, f, indent=4)


# Print the results
if character_file_counts:
    for character, count in character_file_counts.items():
        print(f"角色 '{character}' 共有 {count} 个文件。")
