#include "MyString.h"
#include <cstring>

// Helper function to replace std::min
namespace {
    size_t Min(size_t a, size_t b) { return a < b ? a : b; }
}

// Helper functions
size_t MyString::CalculateSourceLength(const char* source) const {
    return source ? strlen(source) : 0;
}

void MyString::ValidateIndex(int index, bool allow_end) const {
    int max_index = allow_end ? static_cast<int>(size_) : static_cast<int>(size_) - 1;
    if (index < 0 || index > max_index) {
        throw std::out_of_range("Index out of range");
    }
}

void MyString::ValidateCount(int count) const {
    if (count < 0) {
        throw std::out_of_range("Count cannot be negative");
    }
}

void MyString::Reallocate(size_t new_capacity) {
    if (new_capacity <= capacity_) return;
    
    char* new_data = new char[new_capacity];
    if (data_ && size_ > 0) {
        memcpy(new_data, data_, size_);
    }
    new_data[size_] = '\0';
    
    delete[] data_;
    data_ = new_data;
    capacity_ = new_capacity;
}

// Constructors
MyString::MyString() : data_(nullptr), size_(0), capacity_(0) {}

MyString::MyString(const char* source) {
    size_ = CalculateSourceLength(source);
    capacity_ = size_ + 1;
    if (capacity_ == 1) {
        data_ = nullptr;
        capacity_ = 0;
        size_ = 0;
    } else {
        data_ = new char[capacity_];
        memcpy(data_, source, size_);
        data_[size_] = '\0';
    }
}

MyString::MyString(const std::string& source) {
    size_ = source.size();
    capacity_ = size_ + 1;
    if (capacity_ == 1) {
        data_ = nullptr;
        capacity_ = 0;
        size_ = 0;
    } else {
        data_ = new char[capacity_];
        memcpy(data_, source.c_str(), size_);
        data_[size_] = '\0';
    }
}

MyString::MyString(const MyString& source) {
    size_ = source.size_;
    capacity_ = source.capacity_;
    if (capacity_ > 0) {
        data_ = new char[capacity_];
        if (size_ > 0) {
            memcpy(data_, source.data_, size_);
        }
        data_[size_] = '\0';
    } else {
        data_ = nullptr;
    }
}

MyString::MyString(const char* source, int count) {
    ValidateCount(count);
    size_t source_len = CalculateSourceLength(source);
    size_ = Min(source_len, static_cast<size_t>(count));
    capacity_ = size_ + 1;
    if (capacity_ == 1) {
        data_ = nullptr;
        capacity_ = 0;
        size_ = 0;
    } else {
        data_ = new char[capacity_];
        memcpy(data_, source, size_);
        data_[size_] = '\0';
    }
}

MyString::MyString(const std::string& source, int count) {
    ValidateCount(count);
    size_ = Min(source.size(), static_cast<size_t>(count));
    capacity_ = size_ + 1;
    if (capacity_ == 1) {
        data_ = nullptr;
        capacity_ = 0;
        size_ = 0;
    } else {
        data_ = new char[capacity_];
        memcpy(data_, source.c_str(), size_);
        data_[size_] = '\0';
    }
}

MyString::MyString(const MyString& source, int count) {
    ValidateCount(count);
    size_ = Min(source.size_, static_cast<size_t>(count));
    capacity_ = size_ + 1;
    if (capacity_ == 1) {
        data_ = nullptr;
        capacity_ = 0;
        size_ = 0;
    } else {
        data_ = new char[capacity_];
        if (size_ > 0) {
            memcpy(data_, source.data_, size_);
        }
        data_[size_] = '\0';
    }
}

MyString::MyString(int count, char ch) {
    ValidateCount(count);
    size_ = count;
    capacity_ = size_ + 1;
    if (capacity_ == 1) {
        data_ = nullptr;
        capacity_ = 0;
        size_ = 0;
    } else {
        data_ = new char[capacity_];
        memset(data_, ch, size_);
        data_[size_] = '\0';
    }
}

MyString::~MyString() {
    delete[] data_;
}

// Memory management
void MyString::clear() {
    size_ = 0;
    if (data_) {
        data_[0] = '\0';
    }
}

void MyString::shrink_to_fit() {
    if (size_ == 0) {
        delete[] data_;
        data_ = nullptr;
        capacity_ = 0;
        return;
    }
    if (capacity_ > size_ + 1) {
        char* new_data = new char[size_ + 1];
        memcpy(new_data, data_, size_);
        new_data[size_] = '\0';
        delete[] data_;
        data_ = new_data;
        capacity_ = size_ + 1;
    }
}

// Assignment operators
MyString& MyString::operator=(const char* source) {
    size_t new_size = CalculateSourceLength(source);
    size_t new_capacity = new_size + 1;
    if (new_capacity == 1) {
        clear();
        shrink_to_fit(); // To set to (0,0)
        return *this;
    }
    if (capacity_ < new_capacity) {
        delete[] data_;
        capacity_ = new_capacity;
        data_ = new char[capacity_];
    }
    memcpy(data_, source, new_size);
    data_[new_size] = '\0';
    size_ = new_size;
    return *this;
}

MyString& MyString::operator=(char ch) {
    return *this = MyString(1, ch);
}

MyString& MyString::operator=(const std::string& source) {
    size_t new_size = source.size();
    size_t new_capacity = new_size + 1;
    if (new_capacity == 1) {
        clear();
        shrink_to_fit();
        return *this;
    }
    if (capacity_ < new_capacity) {
        delete[] data_;
        capacity_ = new_capacity;
        data_ = new char[capacity_];
    }
    memcpy(data_, source.c_str(), new_size);
    data_[new_size] = '\0';
    size_ = new_size;
    return *this;
}

MyString& MyString::operator=(const MyString& source) {
    if (this == &source) return *this;
    size_t new_size = source.size_;
    size_t new_capacity = new_size + 1;
    if (new_capacity == 1) {
        clear();
        shrink_to_fit();
        return *this;
    }
    if (capacity_ < new_capacity) {
        delete[] data_;
        capacity_ = new_capacity;
        data_ = new char[capacity_];
    }
    if (new_size > 0) {
        memcpy(data_, source.data_, new_size);
    }
    data_[new_size] = '\0';
    size_ = new_size;
    return *this;
}

// Getters
const char* MyString::c_str() const {
    return data_ ? data_ : "";
}

size_t MyString::size() const {
    return size_;
}

size_t MyString::capacity() const {
    return capacity_;
}

bool MyString::empty() const {
    return size_ == 0;
}

// Insertion
void MyString::insert(int index, int count, char ch) {
    ValidateIndex(index, true);
    ValidateCount(count);
    if (count == 0) return;
    size_t new_size = size_ + count;
    Reallocate(new_size + 1);
    memmove(data_ + index + count, data_ + index, size_ - index);
    memset(data_ + index, ch, count);
    size_ = new_size;
    data_[size_] = '\0';
}

void MyString::insert(int index, const char* source) {
    size_t src_len = CalculateSourceLength(source);
    insert(index, source, src_len);
}

void MyString::insert(int index, const std::string& source) {
    insert(index, source.c_str(), source.size());
}

void MyString::insert(int index, const MyString& source) {
    MyString temp(source);
    insert(index, temp.data_, temp.size_);
}

void MyString::insert(int index, const char* source, int count) {
    ValidateIndex(index, true);
    ValidateCount(count);
    if (count == 0) return;
    size_t actual_count = Min(CalculateSourceLength(source), static_cast<size_t>(count));
    if (actual_count == 0) return;
    MyString temp(source, actual_count);
    size_t new_size = size_ + actual_count;
    Reallocate(new_size + 1);
    memmove(data_ + index + actual_count, data_ + index, size_ - index);
    memcpy(data_ + index, temp.data_, actual_count);
    size_ = new_size;
    data_[size_] = '\0';
}

void MyString::insert(int index, const std::string& source, int count) {
    ValidateCount(count);
    size_t actual_count = Min(source.size(), static_cast<size_t>(count));
    insert(index, source.c_str(), actual_count);
}

void MyString::insert(int index, const MyString& source, int count) {
    ValidateCount(count);
    size_t actual_count = Min(source.size_, static_cast<size_t>(count));
    MyString temp(source, actual_count);
    insert(index, temp.data_, temp.size_);
}

void MyString::insert(int index, const char* source, int s_index, int count) {
    ValidateCount(count);
    if (s_index < 0) throw std::out_of_range("Source index out of range");
    size_t src_len = CalculateSourceLength(source);
    if (static_cast<size_t>(s_index) > src_len) throw std::out_of_range("Source index out of range");
    size_t actual_count = Min(src_len - s_index, static_cast<size_t>(count));
    MyString temp(source + s_index, actual_count);
    insert(index, temp.data_, temp.size_);
}

void MyString::insert(int index, const std::string& source, int s_index, int count) {
    ValidateCount(count);
    if (s_index < 0) throw std::out_of_range("Source index out of range");
    size_t src_len = source.size();
    if (static_cast<size_t>(s_index) > src_len) throw std::out_of_range("Source index out of range");
    size_t actual_count = Min(src_len - s_index, static_cast<size_t>(count));
    insert(index, source.c_str() + s_index, actual_count);
}

void MyString::insert(int index, const MyString& source, int s_index, int count) {
    ValidateCount(count);
    if (s_index < 0) throw std::out_of_range("Source index out of range");
    size_t src_len = source.size_;
    if (static_cast<size_t>(s_index) > src_len) throw std::out_of_range("Source index out of range");
    size_t actual_count = Min(src_len - s_index, static_cast<size_t>(count));
    MyString temp(source.data_ + s_index, actual_count);
    insert(index, temp.data_, temp.size_);
}

// Appending
void MyString::append(int count, char ch) {
    insert(size_, count, ch);
}

void MyString::append(const char* source) {
    insert(size_, source);
}

void MyString::append(const std::string& source) {
    insert(size_, source);
}

void MyString::append(const MyString& source) {
    insert(size_, source);
}

void MyString::append(const char* source, int count) {
    insert(size_, source, count);
}

void MyString::append(const std::string& source, int count) {
    insert(size_, source, count);
}

void MyString::append(const MyString& source, int count) {
    insert(size_, source, count);
}

void MyString::append(const char* source, int s_index, int count) {
    insert(size_, source, s_index, count);
}

void MyString::append(const std::string& source, int s_index, int count) {
    insert(size_, source, s_index, count);
}

void MyString::append(const MyString& source, int s_index, int count) {
    insert(size_, source, s_index, count);
}

// Erase
void MyString::erase(int index, int count) {
    ValidateIndex(index, true);
    ValidateCount(count);
    size_t actual_count = Min(size_ - index, static_cast<size_t>(count));
    if (actual_count == 0) return;
    memmove(data_ + index, data_ + index + actual_count, size_ - index - actual_count);
    size_ -= actual_count;
    data_[size_] = '\0';
}

// Replace
void MyString::replace(int index, int count, const char* source) {
    MyString temp(source);
    erase(index, count);
    insert(index, temp);
}

void MyString::replace(int index, int count, const std::string& source) {
    erase(index, count);
    insert(index, source);
}

void MyString::replace(int index, int count, const MyString& source) {
    MyString temp(source);
    erase(index, count);
    insert(index, temp);
}

void MyString::replace(int index, int count, const char* source, int s_count) {
    ValidateCount(s_count);
    MyString temp(source, s_count);
    erase(index, count);
    insert(index, temp);
}

void MyString::replace(int index, int count, const std::string& source, int s_count) {
    ValidateCount(s_count);
    erase(index, count);
    insert(index, source, s_count);
}

void MyString::replace(int index, int count, const MyString& source, int s_count) {
    ValidateCount(s_count);
    MyString temp(source, s_count);
    erase(index, count);
    insert(index, temp);
}

void MyString::replace(int index, int count, const char* source, int s_index, int s_count) {
    ValidateCount(s_count);
    if (s_index < 0) throw std::out_of_range("Source index out of range");
    size_t src_len = CalculateSourceLength(source);
    if (static_cast<size_t>(s_index) > src_len) throw std::out_of_range("Source index out of range");
    size_t actual_count = Min(src_len - s_index, static_cast<size_t>(s_count));
    MyString temp(source + s_index, actual_count);
    erase(index, count);
    insert(index, temp);
}

void MyString::replace(int index, int count, const std::string& source, int s_index, int s_count) {
    ValidateCount(s_count);
    if (s_index < 0) throw std::out_of_range("Source index out of range");
    size_t src_len = source.size();
    if (static_cast<size_t>(s_index) > src_len) throw std::out_of_range("Source index out of range");
    size_t actual_count = Min(src_len - s_index, static_cast<size_t>(s_count));
    erase(index, count);
    insert(index, source.c_str() + s_index, actual_count);
}

void MyString::replace(int index, int count, const MyString& source, int s_index, int s_count) {
    ValidateCount(s_count);
    if (s_index < 0) throw std::out_of_range("Source index out of range");
    size_t src_len = source.size_;
    if (static_cast<size_t>(s_index) > src_len) throw std::out_of_range("Source index out of range");
    size_t actual_count = Min(src_len - s_index, static_cast<size_t>(s_count));
    MyString temp(source.data_ + s_index, actual_count);
    erase(index, count);
    insert(index, temp);
}

// Substring
MyString MyString::substr(int index) const {
    ValidateIndex(index, true);
    return MyString(data_ + index, size_ - index);
}

MyString MyString::substr(int index, int count) const {
    ValidateIndex(index, true);
    ValidateCount(count);
    size_t actual_count = Min(size_ - index, static_cast<size_t>(count));
    return MyString(data_ + index, actual_count);
}

// Concatenation
MyString MyString::operator+(const char* source) const {
    MyString result(*this);
    result.append(source);
    return result;
}

MyString MyString::operator+(const std::string& source) const {
    MyString result(*this);
    result.append(source);
    return result;
}

MyString MyString::operator+(const MyString& source) const {
    MyString result(*this);
    result.append(source);
    return result;
}

MyString& MyString::operator+=(const char* source) {
    append(source);
    return *this;
}

MyString& MyString::operator+=(const std::string& source) {
    append(source);
    return *this;
}

MyString& MyString::operator+=(const MyString& source) {
    append(source);
    return *this;
}

// Indexing
char& MyString::operator[](int index) {
    ValidateIndex(index);
    return data_[index];
}

const char& MyString::operator[](int index) const {
    ValidateIndex(index);
    return data_[index];
}

// Comparison
int MyString::compare(const MyString& other) const {
    size_t min_len = Min(size_, other.size_);
    int result = strncmp(data_ ? data_ : "", other.data_ ? other.data_ : "", min_len);
    if (result != 0) return result;
    if (size_ < other.size_) return -1;
    if (size_ > other.size_) return 1;
    return 0;
}

bool MyString::operator==(const MyString& other) const {
    return compare(other) == 0;
}

bool MyString::operator!=(const MyString& other) const {
    return compare(other) != 0;
}

bool MyString::operator>(const MyString& other) const {
    return compare(other) > 0;
}

bool MyString::operator>=(const MyString& other) const {
    return compare(other) >= 0;
}

bool MyString::operator<(const MyString& other) const {
    return compare(other) < 0;
}

bool MyString::operator<=(const MyString& other) const {
    return compare(other) <= 0;
}

// Search
int MyString::find(const char* substr) const {
    return find(substr, 0);
}

int MyString::find(const std::string& substr) const {
    return find(substr.c_str(), 0);
}

int MyString::find(const MyString& substr) const {
    return find(substr.c_str(), 0);
}

int MyString::find(const char* substr, int index) const {
    if (!substr) return -1;
    if (index < 0) {
        throw std::out_of_range("Index out of range for find (negative)");
    }
    size_t uindex = static_cast<size_t>(index);
    if (uindex > size_) {
        return -1;
    }
    size_t substr_len = strlen(substr);
    if (substr_len == 0) {
        return index;
    }
    if (size_ < substr_len + uindex) {
        return -1;
    }
    for (size_t i = uindex; i <= size_ - substr_len; ++i) {
        if (strncmp(data_ + i, substr, substr_len) == 0) {
            return static_cast<int>(i);
        }
    }
    return -1;
}

int MyString::find(const std::string& substr, int index) const {
    return find(substr.c_str(), index);
}

int MyString::find(const MyString& substr, int index) const {
    return find(substr.c_str(), index);
}