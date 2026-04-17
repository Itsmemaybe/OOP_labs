#ifndef _MYSTRING_H_
#define _MYSTRING_H_

#include <cstddef>
#include <stdexcept>
#include <string>
#include <iostream>

class MyString {
private:
    char* data_;
    size_t size_;
    size_t capacity_;

    void Reallocate(size_t new_capacity);
    void ValidateIndex(int index, bool allow_end = false) const;
    void ValidateCount(int count) const;
    size_t CalculateSourceLength(const char* source) const;

public:
    // Constructors and destructor
    MyString();
    MyString(const char* source);
    MyString(const std::string& source);
    MyString(const MyString& source);
    MyString(const char* source, int count);
    MyString(const std::string& source, int count);
    MyString(const MyString& source, int count);
    MyString(int count, char ch);
    ~MyString();

    // Memory management
    void clear();
    void shrink_to_fit();

    // Assignment operators
    MyString& operator=(const char* source);
    MyString& operator=(char ch);
    MyString& operator=(const std::string& source);
    MyString& operator=(const MyString& source);

    // Getters
    const char* c_str() const;
    size_t size() const;
    size_t capacity() const;
    bool empty() const;

    // Insertion
    void insert(int index, int count, char ch);
    void insert(int index, const char* source);
    void insert(int index, const std::string& source);
    void insert(int index, const MyString& source);
    void insert(int index, const char* source, int count);
    void insert(int index, const std::string& source, int count);
    void insert(int index, const MyString& source, int count);
    void insert(int index, const char* source, int s_index, int count);
    void insert(int index, const std::string& source, int s_index, int count);
    void insert(int index, const MyString& source, int s_index, int count);

    // Appending
    void append(int count, char ch);
    void append(const char* source);
    void append(const std::string& source);
    void append(const MyString& source);
    void append(const char* source, int count);
    void append(const std::string& source, int count);
    void append(const MyString& source, int count);
    void append(const char* source, int s_index, int count);
    void append(const std::string& source, int s_index, int count);
    void append(const MyString& source, int s_index, int count);

    // Erase / replace
    void erase(int index, int count);
    void replace(int index, int count, const char* source);
    void replace(int index, int count, const std::string& source);
    void replace(int index, int count, const MyString& source);
    void replace(int index, int count, const char* source, int s_count);
    void replace(int index, int count, const std::string& source, int s_count);
    void replace(int index, int count, const MyString& source, int s_count);
    void replace(int index, int count, const char* source, int s_index, int s_count);
    void replace(int index, int count, const std::string& source, int s_index, int s_count);
    void replace(int index, int count, const MyString& source, int s_index, int s_count);

    // Substring
    MyString substr(int index) const;
    MyString substr(int index, int count) const;

    // Concatenation
    MyString operator+(const char* source) const;
    MyString operator+(const std::string& source) const;
    MyString operator+(const MyString& source) const;
    MyString& operator+=(const char* source);
    MyString& operator+=(const std::string& source);
    MyString& operator+=(const MyString& source);

    // Indexing
    char& operator[](int index);
    const char& operator[](int index) const;

    // Comparison
    int compare(const MyString& other) const;
    bool operator==(const MyString& other) const;
    bool operator!=(const MyString& other) const;
    bool operator>(const MyString& other) const;
    bool operator>=(const MyString& other) const;
    bool operator<(const MyString& other) const;
    bool operator<=(const MyString& other) const;

    // Search
    int find(const char* substr) const;
    int find(const std::string& substr) const;
    int find(const MyString& substr) const;
    int find(const char* substr, int index) const;
    int find(const std::string& substr, int index) const;
    int find(const MyString& substr, int index) const;

    // Debug
    void PrintDebug() const {
        std::cout << "\"" << (data_ ? data_ : "") << "\" (" << size_ << ", " << capacity_ << ")" << std::endl;
    }
};

#endif // _MYSTRING_H_