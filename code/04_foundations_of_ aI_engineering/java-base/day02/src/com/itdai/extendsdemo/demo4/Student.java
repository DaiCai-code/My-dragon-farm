package com.itdai.extendsdemo.demo4;

import java.util.Objects;

public class Student extends Person {
    private String school;
    private int grade;
    private String major;


    public void eat() {
        System.out.println("学生吃吃吃");
    }

    public void sleep() {
        System.out.println("学生睡睡睡");
    }

    public Student(String name, int age, String school, int grade, String major) {
        super(name, age);
        this.school = school;
        this.grade = grade;
        this.major = major;
    }

    public Student(String school, int grade, String major) {
        this.school = school;
        this.grade = grade;
        this.major = major;
    }

    public Student() {
    }

    public String getSchool() {
        return school;
    }

    public void setSchool(String school) {
        this.school = school;
    }

    public int getGrade() {
        return grade;
    }

    public void setGrade(int grade) {
        this.grade = grade;
    }

    public String getMajor() {
        return major;
    }

    public void setMajor(String major) {
        this.major = major;
    }


    @Override
    public String toString() {
        return "Student{" +
                super.toString() +
                ", school='" + school + '\'' +
                ", grade=" + grade +
                ", major='" + major + '\'' +
                '}';
    }


    @Override
    public boolean equals(Object o) {
        if (o == null || getClass() != o.getClass()) return false;

        Student student = (Student) o;
        return grade == student.grade
                && getAge() == student.getAge()
                && Objects.equals(getName(), student.getName())
                && Objects.equals(school, student.school)
                && Objects.equals(major, student.major);
    }

    @Override
    public int hashCode() {
        int result = Objects.hashCode(getName());
        result = 31 * result + getAge();
        result = 31 * result + Objects.hashCode(school);
        result = 31 * result + grade;
        result = 31 * result + Objects.hashCode(major);
        return result;
    }
}
