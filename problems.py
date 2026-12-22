# Add a problem by copying one block. Each test is [arguments, expected result].
PROBLEMS = {
    "sum-list": {"title": "Sum of a list", "level": "Easy",
        "text": "Return the sum of all numbers in the list.",
        "starter": "def solve(numbers):\n    # write your code here\n    pass\n",
        "tests": [[[[1, 2, 3]], 6], [[[]], 0], [[[-5, 5, 10]], 10]]},
    "palindrome": {"title": "Palindrome check", "level": "Easy",
        "text": "Return True if the word reads the same backwards, ignoring letter case.",
        "starter": "def solve(word):\n    pass\n",
        "tests": [[["level"], True], [["Madam"], True], [["python"], False]]},
    "two-sum": {"title": "Two sum", "level": "Medium",
        "text": "Return the two indexes, smaller first, of the numbers that add up to target. Exactly one answer exists.",
        "starter": "def solve(numbers, target):\n    pass\n",
        "tests": [[[[2, 7, 11, 15], 9], [0, 1]], [[[3, 2, 4], 6], [1, 2]], [[[3, 3], 6], [0, 1]]]},
}
