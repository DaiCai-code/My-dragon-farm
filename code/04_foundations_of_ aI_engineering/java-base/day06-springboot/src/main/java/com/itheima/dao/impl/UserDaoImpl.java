package com.itheima.dao.impl;
import com.itheima.dao.UserDao;
import com.itheima.pojo.User;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.List;

@Repository
public class UserDaoImpl implements UserDao {

    //dao: 接收service层的参数， 操作表数据 ，返回结果给service层
    public List<User> getUsers() {
        System.out.println("进入dao层开始查询表数据~");

        List<User> users = new ArrayList<>();
        users.add(new User("张三", 18, "抽烟"));
        users.add(new User("李四", 19, "喝酒"));
        users.add(new User("王二", 20, "烫头"));
        users.add(new User("麻子", 21, "学习"));
        System.out.println("查询表数据完成,返回结果给service层~");
        return users;

    }
}
