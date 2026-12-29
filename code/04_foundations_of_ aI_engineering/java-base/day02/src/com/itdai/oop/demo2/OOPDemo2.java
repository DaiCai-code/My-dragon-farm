package com.itdai.oop.demo2;

public class OOPDemo2 {
    public static void main(String[] args) {
        Student s1 = new Student();
        s1.setAge(22);
        s1.setName("张三");
        s1.setMajor("计算机科学");
        System.out.println("姓名：" + s1.getName() + ", 年龄：" + s1.getAge() + ", 专业：" + s1.getMajor());

    }
}
