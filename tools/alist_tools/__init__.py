import os

alist_user = None
alist_client = None

# Optional AList support - only initialize if environment variables are set
# This allows the server to run without AList configuration
if os.getenv("ALIST_SERVER"):
    try:
        import asyncio
        from alist import AList, AListUser

        async def init_alist():
            global alist_user, alist_client
            alist_user = AListUser(os.getenv("ALIST_USERNAME"), os.getenv("ALIST_PASSWORD"))
            alist_client = AList(os.getenv("ALIST_SERVER"))  # 服务器 URL
            await alist_client.login(alist_user)  # 异步调用

        asyncio.run(init_alist())
    except ImportError:
        pass  # AList not available, tools will gracefully fail