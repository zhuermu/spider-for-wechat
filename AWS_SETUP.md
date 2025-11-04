# AWS凭证配置指南

## 为什么需要配置AWS凭证？

定时任务会将汇总的文章数据上传到AWS S3存储桶，需要AWS凭证才能访问S3。

## 配置方式（四选一）

### 方式1：在config.yaml中配置（推荐）

最简单直接的方式，将AWS凭证写入配置文件。

编辑 `config.yaml`：

```yaml
s3:
  bucket: "your-bucket-name"
  prefix: "articles/"
  region: "us-east-1"
  aws_access_key_id: "AKIA..."
  aws_secret_access_key: "your_secret_key"
```

**注意**：
- config.yaml已在.gitignore中，不会被提交到Git
- 确保文件权限安全，不要分享给他人

### 方式2：使用配置工具

最简单的方式，会自动创建AWS配置文件。

```bash
python setup_aws_config.py
```

按提示输入：
- AWS Access Key ID
- AWS Secret Access Key  
- AWS Region（默认 us-east-1）

### 方式2：使用环境变量

临时设置（仅当前会话有效）：

```bash
set AWS_ACCESS_KEY_ID=your_access_key_here
set AWS_SECRET_ACCESS_KEY=your_secret_key_here
set AWS_DEFAULT_REGION=us-east-1
```

永久设置（所有会话有效）：

```bash
setx AWS_ACCESS_KEY_ID "your_access_key_here"
setx AWS_SECRET_ACCESS_KEY "your_secret_key_here"
setx AWS_DEFAULT_REGION "us-east-1"
```

注意：使用`setx`后需要重新打开命令行窗口。

### 方式3：使用AWS CLI

如果已安装AWS CLI：

```bash
aws configure
```

按提示输入凭证信息。

## 获取AWS凭证

### 1. 登录AWS控制台

访问：https://console.aws.amazon.com/

### 2. 创建IAM用户

1. 进入 IAM 服务
2. 点击"用户" → "添加用户"
3. 输入用户名（如：wechat-scraper）
4. 选择"访问密钥 - 编程访问"
5. 点击"下一步"

### 3. 设置权限

选择"直接附加现有策略"，搜索并选择：
- `AmazonS3FullAccess`（完整S3访问）

或创建自定义策略（最小权限）：
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::wechat-articles-xiaowely-us",
        "arn:aws:s3:::wechat-articles-xiaowely-us/*"
      ]
    }
  ]
}
```

### 4. 获取凭证

创建完成后，会显示：
- Access Key ID（访问密钥ID）
- Secret Access Key（秘密访问密钥）

**重要：** 立即保存这些信息，Secret Access Key只显示一次！

## 验证配置

运行测试脚本验证AWS凭证是否配置正确：

```bash
python test_s3_upload.py
```

如果看到：
```
✓ S3上传测试成功！
✓ 文件已上传到: s3://wechat-articles-xiaowely-us/articles/test_upload.json
```

说明配置成功！

## 常见问题

### Q: 提示"Unable to locate credentials"

A: AWS凭证未配置或配置不正确，请按上述方式重新配置。

### Q: 提示"Access Denied"

A: IAM用户权限不足，需要添加S3访问权限。

### Q: 提示"NoSuchBucket"

A: S3存储桶不存在，请检查`config.yaml`中的`s3.bucket`配置。

### Q: 环境变量设置后不生效

A: 
1. 使用`setx`后需要重新打开命令行窗口
2. 或者在当前窗口重新设置一次（使用`set`而不是`setx`）

### Q: 如何查看当前配置

```bash
# 查看环境变量
echo %AWS_ACCESS_KEY_ID%
echo %AWS_DEFAULT_REGION%

# 查看配置文件
type %USERPROFILE%\.aws\credentials
type %USERPROFILE%\.aws\config
```

## 安全建议

1. **不要在代码中硬编码凭证**
2. **不要将凭证提交到Git仓库**
3. **定期轮换访问密钥**
4. **使用最小权限原则**
5. **不要分享你的Secret Access Key**

## 配置文件位置

- Windows: `C:\Users\你的用户名\.aws\`
- Linux/Mac: `~/.aws/`

包含两个文件：
- `credentials` - 存储访问密钥
- `config` - 存储区域等配置

## 相关文档

- [AWS IAM 用户指南](https://docs.aws.amazon.com/IAM/latest/UserGuide/)
- [AWS CLI 配置](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)
- [boto3 凭证配置](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/credentials.html)
