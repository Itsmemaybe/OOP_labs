#include "MyString.h"
#include <iostream>

void test_basic_functionality() {
    std::cout << "/// Testing Basic Functionality ///" << std::endl;
    
    MyString str1;
    std::cout << "Default constructor: "; str1.PrintDebug();
    
    MyString str2("Hello");
    std::cout << "C-string constructor: "; str2.PrintDebug();
    
    MyString str3(std::string("World"));
    std::cout << "std::string constructor: "; str3.PrintDebug();
    
    MyString str4(str2);
    std::cout << "Copy constructor: "; str4.PrintDebug();
    
    MyString str5(5, '!');
    std::cout << "Count-char constructor: "; str5.PrintDebug();
}

void test_operations() {
    std::cout << "\n/// Testing Operations ///" << std::endl;
    
    MyString str("Hello");
    std::cout << "Original: "; str.PrintDebug();
    
    str.append(" World");
    std::cout << "After append: "; str.PrintDebug();
    
    str.insert(5, " Beautiful");
    std::cout << "After insert: "; str.PrintDebug();
    
    str.erase(5, 10);
    std::cout << "After erase: "; str.PrintDebug();
    
    str.replace(6, 5, "There");
    std::cout << "After replace: "; str.PrintDebug();
    
    MyString sub = str.substr(6, 5);
    std::cout << "Substring: "; sub.PrintDebug();
}

void test_comparisons() {
    std::cout << "\n/// Testing Comparisons ///" << std::endl;
    
    MyString str1("apple");
    MyString str2("banana");
    MyString str3("apple");
    
    std::cout << "str1 == str3: " << (str1 == str3) << std::endl;
    std::cout << "str1 != str2: " << (str1 != str2) << std::endl;
    std::cout << "str1 < str2: " << (str1 < str2) << std::endl;
    std::cout << "str2 > str1: " << (str2 > str1) << std::endl;
}

int main() {
    test_basic_functionality();
    test_operations();
    test_comparisons();
    return 0;
}