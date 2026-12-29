package com.itdai.oop.demo3;

public class Student {
    private String name;
    private int age;
    private String major;
    private double gpa;
    private String id;
    private String address;
    private String phone;
    private String email;

    public Student() {
    }

    public Student(String phone, String name, int age, String major, double gpa, String id, String address, String email) {
        this.phone = phone;
        this.name = name;
        this.age = age;
        this.major = major;
        this.gpa = gpa;
        this.id = id;
        this.address = address;
        this.email = email;
    }

    public String getPhone() {
        return phone;
    }

    public void setPhone(String phone) {
        this.phone = phone;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getAge() {
        return age;
    }

    public void setAge(int age) {
        this.age = age;
    }

    public String getMajor() {
        return major;
    }

    public void setMajor(String major) {
        this.major = major;
    }

    public double getGpa() {
        return gpa;
    }

    public void setGpa(double gpa) {
        this.gpa = gpa;
    }

    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public String getAddress() {
        return address;
    }

    public void setAddress(String address) {
        this.address = address;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }
}
