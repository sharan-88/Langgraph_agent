

# this toos analyzes user data and seperates it into is it study related or general

@tools
def analyze_user_data(user_data):
    """
    Analyzes user data to determine if it is study-related or general.
    
    Args:
        user_data (list): A list of strings representing user data entries.
        
    Returns:
        dict: A dictionary with two keys, 'study_related' and 'general', each containing a list of corresponding entries.
    """
    study_related = []
    general = []
    
    for entry in user_data:
        if "study" in entry.lower() or "homework" in entry.lower() or "assignment" in entry.lower():
            study_related.append(entry)
        else:
            general.append(entry)
    
    return {
        'study_related': study_related,
        'general': general
    }    