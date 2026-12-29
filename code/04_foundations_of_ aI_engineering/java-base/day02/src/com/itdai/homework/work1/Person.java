package com.itdai.homework.work1;

public class Person {
    private String name;
    private int age;
    private String sex;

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
        //年龄0-150
        if (age < 0 || age > 150) {
            System.out.println("年龄输入有误");
            return;
        }
        this.age = age;
    }

    public String getSex() {
        return sex;
    }

    public void setSex(String sex) {
        //性别不能为空
        if (sex == null || sex.isEmpty()) {
            System.out.println("性别不能为空");
            return;
        }
        this.sex = sex;
    }
}
