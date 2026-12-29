package com.itdai.string;

public class Demo04 {

    public static void main(String[] args) {

        String str1 = "元旦放假两天,真开心~~";
        System.out.println(str1.length());// 获取字符串的长度（字符的个数）

        System.out.println(str1.charAt(0));//根据索引获取字符串中的某个字符

        char[] array = str1.toCharArray(); //将字符串转为字符数组
        //字符数组特殊:直接打印字符数组的数组名,打印的是元素内容
        System.out.println(array);

        System.out.println(str1.equals("元旦放假两天,真开心~~"));  //比较两个字符串是否相同

        System.out.println("abc".equals("ABC"));
        System.out.println("abc".equalsIgnoreCase("ABC"));//忽略大大小写比较两个字符串是否相同

        String newString = str1.substring(1, 4);//截取字符串： 从参数1索引开始， 到参数2索引结束（不包含结束索引）
        System.out.println(newString);

        String newString2 = str1.substring(3);//截取字符串： 从指定索引开始截取到最后（包含指定索引）
        System.out.println(newString2);

        String newString3 = str1.replace("真开心","非常高兴");//将参数1字符子串 替换为  参数2子串
        System.out.println(newString3);

        System.out.println(str1.contains("高兴"));//判断字符串中是否包含某一个子串

        System.out.println(str1.startsWith("元旦"));//判断是否以某一个子串开头
        System.out.println(str1.startsWith("1元旦"));

        String[] split = str1.split(",");//按照子串切割原字符串，结果通过字符串数组存储
        for (String s : split) {
            System.out.println(s);
        }
    }
}
