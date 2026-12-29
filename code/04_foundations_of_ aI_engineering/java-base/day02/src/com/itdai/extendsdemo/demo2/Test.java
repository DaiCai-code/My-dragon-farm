package com.itdai.extendsdemo.demo2;

public class Test {
    public static void main(String[] args) {

        Student student = new Student();
        student.setAge(18);
        student.setName("张三");
        student.setHeight(1.75);
        student.setHobby("coding");

        Teacher teacher = new Teacher();
        teacher.setAge(30);
        teacher.setName("李四");
        teacher.setHeight(1.70);
        teacher.setSkill("teaching");

        // 输出学生和教师的信息
        System.out.println("Student: " + student.getName() + ", " + student.getAge() + ", " + student.getHeight() + ", " + student.getHobby());
        System.out.println("Teacher: " + teacher.getName() + ", " + teacher.getAge() + ", " + teacher.getHeight() + ", " + teacher.getSkill());

    }
}
