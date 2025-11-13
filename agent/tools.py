def search_restaurants(cuisine: str = "", location: str = "", guests: int = None, datetime: str = "", restaurants=None):
    """
    Searches GoodFoods branches based on location and cuisine preferences.
    """
    cuisine = cuisine.lower() if cuisine else ""
    location = location.lower() if location else ""

    results = []
    for branch in restaurants:
        if (
            cuisine in branch["cuisine"].lower()
            or location in branch["location"].lower()
            or cuisine in branch["name"].lower()
        ):
            results.append(branch)

    if not results:
        return {"message": "I couldn’t find any GoodFoods branches matching your query. Try another area or cuisine."}

    msg = "Here are the GoodFoods branches I found:\n\n"
    for b in results:
        msg += (
            f"🏢 **{b['name']} - {b['location']}**\n"
            f"🍴 Cuisine: {b['cuisine']}\n"
            f"🪑 Seating Capacity: {b['seating_capacity']}\n"
            f"🆔 Branch ID: `{b['id']}`\n\n"
        )
    return {"message": msg}


def book_table(restaurant_id: str, guests: int, datetime: str, restaurants=None):
    """
    Books a table at the specified GoodFoods branch.
    """
    for branch in restaurants:
        if branch["id"].lower() == restaurant_id.lower():
            return {
                "message": f"✅ Your table at **{branch['name']} - {branch['location']}** "
                           f"has been reserved for {guests} guests on {datetime}! 🍽️"
            }
    return {"message": "Could not find that branch. Please check the branch ID or name."}
