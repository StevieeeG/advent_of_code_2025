from solution import is_invalid_id

def test():
    # Part 1 cases (still valid if repeated twice)
    assert is_invalid_id(55) == True
    assert is_invalid_id(6464) == True
    assert is_invalid_id(123123) == True
    assert is_invalid_id(99) == True
    
    # Part 2 new cases
    assert is_invalid_id(12341234) == True # 2 times
    assert is_invalid_id(123123123) == True # 3 times
    assert is_invalid_id(1212121212) == True # 5 times
    assert is_invalid_id(1111111) == True # 7 times
    
    # Example cases from prompt
    assert is_invalid_id(11) == True
    assert is_invalid_id(22) == True
    assert is_invalid_id(99) == True
    assert is_invalid_id(111) == True
    assert is_invalid_id(999) == True
    assert is_invalid_id(1010) == True
    assert is_invalid_id(1188511885) == True
    assert is_invalid_id(222222) == True
    assert is_invalid_id(446446) == True
    assert is_invalid_id(38593859) == True
    assert is_invalid_id(565656) == True
    assert is_invalid_id(824824824) == True
    assert is_invalid_id(2121212121) == True

    # False cases
    assert is_invalid_id(123) == False
    assert is_invalid_id(1213) == False
    assert is_invalid_id(123124) == False
    assert is_invalid_id(1) == False
    assert is_invalid_id(1698522) == False
    
    print("All tests passed!")

if __name__ == "__main__":
    test()
