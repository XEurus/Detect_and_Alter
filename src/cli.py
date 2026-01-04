import argparse
import sys
from pathlib import Path

from src.config.logging import setup_logging
from src.config.settings import load_config, set_config
from src.services.face_registry import FaceRegistry


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="人脸注册工具 - 注册和管理已知人脸"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/config.yaml",
        help="配置文件路径",
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    register_parser = subparsers.add_parser("register", help="注册新人脸")
    register_parser.add_argument("--name", required=True, help="人员姓名")
    register_parser.add_argument("--image", required=True, help="人脸图片路径")
    register_parser.add_argument("--notes", help="备注信息")

    subparsers.add_parser("list", help="列出所有已注册人脸")

    delete_parser = subparsers.add_parser("delete", help="删除已注册人脸")
    delete_parser.add_argument("--id", required=True, help="人员ID")

    return parser.parse_args()


def cmd_register(args: argparse.Namespace) -> int:
    registry = FaceRegistry()

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"错误: 图片文件不存在: {args.image}")
        return 1

    print(f"正在注册人脸: {args.name}...")
    face = registry.register_face(
        person_name=args.name,
        image_path=str(image_path),
        notes=args.notes,
    )

    if face is None:
        print("错误: 注册失败，请确保图片中包含清晰的人脸")
        return 1

    print(f"注册成功!")
    print(f"  ID: {face.person_id}")
    print(f"  姓名: {face.person_name}")
    print(f"  注册时间: {face.registered_at}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    registry = FaceRegistry()
    count = registry.load_known_faces()

    if count == 0:
        print("暂无已注册的人脸")
        return 0

    print(f"已注册人脸 ({count} 人):")
    print("-" * 60)

    for face in registry.list_faces():
        print(f"ID: {face.person_id}")
        print(f"  姓名: {face.person_name}")
        print(f"  注册时间: {face.registered_at}")
        if face.notes:
            print(f"  备注: {face.notes}")
        print()

    return 0


def cmd_delete(args: argparse.Namespace) -> int:
    registry = FaceRegistry()
    registry.load_known_faces()

    face = registry.get_face(args.id)
    if face is None:
        print(f"错误: 未找到ID为 {args.id} 的人脸记录")
        return 1

    print(f"将要删除: {face.person_name} (ID: {face.person_id})")
    confirm = input("确认删除? (y/n): ")

    if confirm.lower() != "y":
        print("已取消")
        return 0

    if registry.delete_face(args.id):
        print("删除成功")
        return 0
    else:
        print("删除失败")
        return 1


def main() -> int:
    args = parse_args()

    config = load_config(args.config)
    set_config(config)
    setup_logging()

    if args.command == "register":
        return cmd_register(args)
    elif args.command == "list":
        return cmd_list(args)
    elif args.command == "delete":
        return cmd_delete(args)
    else:
        print("请指定命令: register, list, delete")
        print("使用 --help 查看帮助")
        return 1


if __name__ == "__main__":
    sys.exit(main())
