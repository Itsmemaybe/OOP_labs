#include <pybind11/pybind11.h>
#include <pybind11/operators.h>
#include <pybind11/stl.h>
#include "MyString.h"

namespace py = pybind11;

PYBIND11_MODULE(mystring, m) {
    py::class_<MyString>(m, "MyString")
        .def(py::init<>())                                    // MyString()
        .def(py::init<const char*>())                         // MyString(const char*)
        .def(py::init<const char*, int>())                    // MyString(const char*, int count)
        .def(py::init<int, char>())                           // MyString(int count, char ch)
        .def(py::init<const MyString&>())                     // MyString(const MyString&)


        .def("clear", &MyString::clear)
        .def("shrink_to_fit", &MyString::shrink_to_fit)

        .def("c_str", [](const MyString& self) { 
            return std::string(self.c_str()); 
        })
        .def("size", &MyString::size)
        .def("capacity", &MyString::capacity)
        .def("empty", &MyString::empty)


        .def("insert", static_cast<void (MyString::*)(int, int, char)>(&MyString::insert))
        .def("insert", static_cast<void (MyString::*)(int, const char*)>(&MyString::insert))
        .def("insert", static_cast<void (MyString::*)(int, const MyString&)>(&MyString::insert))
        .def("insert", static_cast<void (MyString::*)(int, const char*, int)>(&MyString::insert))
        .def("insert", static_cast<void (MyString::*)(int, const char*, int, int)>(&MyString::insert))

        .def("append", static_cast<void (MyString::*)(const char*)>(&MyString::append))
        .def("append", static_cast<void (MyString::*)(int, char)>(&MyString::append))
        .def("append", static_cast<void (MyString::*)(const char*, int)>(&MyString::append))

        .def("append", [](MyString& self, const char* source, int s_index, int count) {
            self.append(source, s_index, count);
        })

        .def("erase", &MyString::erase)

        .def("replace", static_cast<void (MyString::*)(int, int, const char*)>(&MyString::replace))
        .def("replace", static_cast<void (MyString::*)(int, int, const MyString&)>(&MyString::replace))
        .def("replace", static_cast<void (MyString::*)(int, int, const char*, int)>(&MyString::replace))

        .def("substr", static_cast<MyString (MyString::*)(int) const>(&MyString::substr))
        .def("substr", static_cast<MyString (MyString::*)(int, int) const>(&MyString::substr))

        .def("__add__", [](const MyString &self, const char* source) { 
            return self + source; 
        }, py::is_operator())
        .def("__add__", [](const MyString &self, const MyString &source) { 
            return self + source; 
        }, py::is_operator())
        
        .def("__iadd__", [](MyString &self, const char* source) { 
            self += source; 
            return self; 
        }, py::is_operator())
        .def("__iadd__", [](MyString &self, const MyString &source) { 
            self += source; 
            return self; 
        }, py::is_operator())

        .def(py::self == py::self)
        .def(py::self != py::self)
        .def(py::self > py::self)
        .def(py::self >= py::self)
        .def(py::self < py::self)
        .def(py::self <= py::self)

        .def("find", static_cast<int (MyString::*)(const char*) const>(&MyString::find))
        .def("find", static_cast<int (MyString::*)(const char*, int) const>(&MyString::find))

        .def("__str__", [](const MyString &s) { 
            return std::string(s.c_str()); 
        })
        .def("__len__", &MyString::size)
        .def("__repr__", [](const MyString &s) { 
            return std::string("\"") + s.c_str() + "\""; 
        });
}
