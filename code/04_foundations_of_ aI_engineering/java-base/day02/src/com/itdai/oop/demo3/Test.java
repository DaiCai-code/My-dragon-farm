package com.itdai.oop.demo3;

public class Test {
    public static void main(String[] args) {
        Student s1 = new Student();
        s1.setName("张三");
        s1.setAge(18);
        s1.setMajor("计算机科学");
        s1.setGpa(3.8);
        System.out.println("姓名：" + s1.getName() + ", 年龄：" + s1.getAge() + ", 专业：" + s1.getMajor() + ", GPA：" + s1.getGpa());

        Student s2 = new Student("12345678901", "李斯", 22, "软件工程", 3.7, "007", "中国", "lisi@example.com");
        System.out.println("姓名：" + s2.getName() + ", 年龄：" + s2.getAge() + ", 专业：" + s2.getMajor() + ", GPA：" + s2.getGpa());
    }
}
