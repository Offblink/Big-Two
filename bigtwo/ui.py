"""tkinter 界面：欢迎页、牌桌、出牌历史与 AI 对话。规则全在 rules.py。"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog

from .rules import BigTwoGame


class BigTwoApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("锄大地")
        self.root.geometry("1000x700")
        self.root.configure(bg="#2E8B57")  # 海绿色背景
        
        # 创建菜单
        self.create_menu()
        
        # 游戏状态变量
        self.game = None
        self.selected_cards = []
        self.ai_thinking = False
        
        # 创建游戏界面
        self.create_welcome_screen()
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        
        # 游戏菜单
        game_menu = tk.Menu(menubar, tearoff=0)
        game_menu.add_command(label="新游戏", command=self.start_new_game)
        game_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="游戏", menu=game_menu)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="游戏规则", command=self.show_rules)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        self.root.config(menu=menubar)
    
    def create_welcome_screen(self):
        """创建欢迎界面"""
        self.clear_frame()
        
        # 欢迎标题
        title_label = tk.Label(
            self.root, 
            text="锄大地", 
            font=("Arial", 50, "bold"),
            bg="#2E8B57",
            fg="white"
        )
        title_label.pack(pady=50)
        
        # 游戏规则按钮
        rules_btn = tk.Button(
            self.root,
            text="游戏规则",
            font=("Arial", 14),
            command=self.show_rules,
            bg="#3CB371",
            fg="white",
            width=15,
            height=2
        )
        rules_btn.pack(pady=10)
        
        # 开始游戏按钮
        start_btn = tk.Button(
            self.root,
            text="开始游戏",
            font=("Arial", 14),
            command=self.start_new_game,
            bg="#3CB371",
            fg="white",
            width=15,
            height=2
        )
        start_btn.pack(pady=10)
        
        # 退出按钮
        exit_btn = tk.Button(
            self.root,
            text="退出游戏",
            font=("Arial", 14),
            command=self.root.quit,
            bg="#CD5C5C",
            fg="white",
            width=15,
            height=2
        )
        exit_btn.pack(pady=10)
    
    def show_rules(self):
        """显示游戏规则"""
        rules = """
        锄大地游戏规则:
        
        1. 牌大小顺序: 2 > A > K > Q > J > 10 > ... > 3
        2. 花色大小: 黑桃(♠) > 红心(♥) > 梅花(♣) > 方块(♦)
        3. 特殊规则: 顺子 < 同花 < 葫芦 < 四带一 < 同花顺
        4. 出牌数必须与上家相同（首回合例外）
        5. 首回合必须包含最小牌(方块3或最小牌)
        6. 牌型: 单张、对子、三条、顺子、同花、葫芦、四带一、同花顺
        7. '过牌'表示跳过本轮
        
        游戏目标: 第一个出完所有手牌的玩家获胜!
        """
        messagebox.showinfo("游戏规则", rules)
    
    def start_new_game(self):
        """开始新游戏"""
        # 获取玩家数量
        num_players = simpledialog.askinteger(
            "玩家数量", 
            "请输入玩家数量 (2, 3, 4):", 
            minvalue=2, 
            maxvalue=4
        )
        
        if not num_players:
            return
        
        # 设置AI玩家
        ai_players = []
        if num_players == 2:
            # 询问是否添加AI对手
            add_ai = messagebox.askyesno("AI对手", "是否添加AI对手?")
            if add_ai:
                ai_players = [1]  # 玩家1为AI
        
        self.game = BigTwoGame(num_players, ai_players)
        self.create_game_interface()
        
        # 如果当前玩家是AI，自动进行回合
        if self.game.current_player in self.game.ai_players:
            self.ai_play()
    
    def clear_frame(self):
        """清除当前界面"""
        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Menu):
                widget.destroy()
    
    def create_game_interface(self):
        """创建游戏界面"""
        self.clear_frame()
        
        # 创建顶部状态栏
        self.create_status_bar()
        
        # 创建对手手牌区域
        self.create_opponents_area()
        
        # 创建当前玩家手牌区域
        self.create_player_hand_area()
        
        # 创建操作按钮区域
        self.create_action_buttons()
        
        # 创建出牌历史区域
        self.create_history_area()
        
        # 创建对话区域
        self.create_dialogue_area()
        
        # 更新界面
        self.update_interface()
    
    def create_status_bar(self):
        """创建顶部状态栏"""
        status_frame = tk.Frame(self.root, bg="#3CB371", height=50)
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_label = tk.Label(
            status_frame,
            text="游戏进行中...",
            font=("Arial", 12, "bold"),
            bg="#3CB371",
            fg="white"
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        self.turn_label = tk.Label(
            status_frame,
            text=f"当前玩家: {self.game.current_player}",
            font=("Arial", 12),
            bg="#3CB371",
            fg="white"
        )
        self.turn_label.pack(side=tk.RIGHT, padx=10)
    
    def create_opponents_area(self):
        """创建对手手牌区域"""
        opponents_frame = tk.Frame(self.root, bg="#2E8B57")
        opponents_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建对手区域
        self.opponent_frames = []
        for i in range(1, self.game.num_players):
            frame = tk.Frame(opponents_frame, bg="#2E8B57")
            frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # 显示玩家标识（如果是AI则添加AI标记）
            player_type = "AI" if i in self.game.ai_players else "玩家"
            label = tk.Label(
                frame,
                text=f"{player_type} {i}",
                font=("Arial", 10, "bold"),
                bg="#2E8B57",
                fg="white"
            )
            label.pack(anchor=tk.W)
            
            card_frame = tk.Frame(frame, bg="#2E8B57")
            card_frame.pack(fill=tk.BOTH, expand=True)
            
            self.opponent_frames.append(card_frame)
    
    def create_player_hand_area(self):
        """创建当前玩家手牌区域"""
        player_frame = tk.Frame(self.root, bg="#2E8B57", height=200)
        player_frame.pack(fill=tk.X, padx=10, pady=5)
        
        label = tk.Label(
            player_frame,
            text="你的手牌",
            font=("Arial", 10, "bold"),
            bg="#2E8B57",
            fg="white"
        )
        label.pack(anchor=tk.W)
        
        self.player_hand_frame = tk.Frame(player_frame, bg="#2E8B57")
        self.player_hand_frame.pack(fill=tk.BOTH, expand=True)
    
    def create_action_buttons(self):
        """创建操作按钮区域"""
        action_frame = tk.Frame(self.root, bg="#2E8B57")
        action_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.play_button = tk.Button(
            action_frame,
            text="出牌",
            font=("Arial", 12),
            command=self.play_cards,
            bg="#3CB371",
            fg="white",
            width=10,
            state=tk.DISABLED
        )
        self.play_button.pack(side=tk.LEFT, padx=10)
        
        self.pass_button = tk.Button(
            action_frame,
            text="过牌",
            font=("Arial", 12),
            command=self.pass_turn,
            bg="#CD5C5C",
            fg="white",
            width=10
        )
        self.pass_button.pack(side=tk.LEFT, padx=10)
        
        self.restart_button = tk.Button(
            action_frame,
            text="重新开始",
            font=("Arial", 12),
            command=self.start_new_game,
            bg="#4682B4",
            fg="white",
            width=10
        )
        self.restart_button.pack(side=tk.RIGHT, padx=10)
    
    def create_history_area(self):
        """创建出牌历史区域"""
        history_frame = tk.Frame(self.root, bg="#2E8B57")
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        label = tk.Label(
            history_frame,
            text="出牌历史",
            font=("Arial", 10, "bold"),
            bg="#2E8B57",
            fg="white"
        )
        label.pack(anchor=tk.W)
        
        self.history_text = tk.Text(
            history_frame,
            height=5,
            bg="#F0FFF0",
            fg="black",
            font=("Arial", 10)
        )
        self.history_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.history_text.config(state=tk.DISABLED)
    
    def create_dialogue_area(self):
        """创建对话区域"""
        dialogue_frame = tk.Frame(self.root, bg="#2E8B57")
        dialogue_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        label = tk.Label(
            dialogue_frame,
            text="游戏对话",
            font=("Arial", 10, "bold"),
            bg="#2E8B57",
            fg="white"
        )
        label.pack(anchor=tk.W)
        
        self.dialogue_text = tk.Text(
            dialogue_frame,
            height=3,
            bg="#FFF0F0",
            fg="black",
            font=("Arial", 10)
        )
        self.dialogue_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.dialogue_text.config(state=tk.DISABLED)
    
    def update_interface(self):
        """更新游戏界面"""
        if not self.game:
            return
        
        # 获取当前游戏状态
        state = self.game.get_game_state(self.game.current_player)
        
        # 更新状态栏
        self.turn_label.config(text=f"当前玩家: {self.game.current_player}")
        
        if self.game.finished:
            self.status_label.config(text=f"游戏结束! 玩家 {self.game.winner} 获胜!")
            self.play_button.config(state=tk.DISABLED)
            self.pass_button.config(state=tk.DISABLED)
        else:
            self.status_label.config(text="游戏进行中...")
            self.play_button.config(state=tk.NORMAL if self.selected_cards else tk.DISABLED)
            self.pass_button.config(state=tk.NORMAL)
        
        # 更新对手区域
        for i, frame in enumerate(self.opponent_frames):
            # 清除之前的卡片
            for widget in frame.winfo_children():
                widget.destroy()
            
            # 获取对手ID
            opponent_id = (self.game.current_player + i + 1) % self.game.num_players
            
            # 显示对手手牌数量
            count = state[f"player_{opponent_id}_cards_count"]
            player_type = "AI" if opponent_id in self.game.ai_players else "玩家"
            label = tk.Label(
                frame,
                text=f"{player_type} {opponent_id} - {count}张牌",
                font=("Arial", 10),
                bg="#2E8B57",
                fg="white"
            )
            label.pack(anchor=tk.W)
            
            # 显示对手手牌（背面）
            for _ in range(min(count, 10)):  # 最多显示10张牌
                card_label = tk.Label(
                    frame, 
                    text="🂠",  # 使用扑克牌背面符号
                    font=("Arial", 16),
                    bg="white",
                    fg="black",
                    width=3,
                    height=2,
                    relief=tk.RAISED,
                    borderwidth=2
                )
                card_label.pack(side=tk.LEFT, padx=2)
            
            # 如果对手只剩一张牌，添加警告
            if count == 1 and opponent_id not in self.game.ai_players:
                warning_label = tk.Label(
                    frame,
                    text="⚠️ 只剩一张牌!",
                    font=("Arial", 10, "bold"),
                    bg="#2E8B57",
                    fg="red"
                )
                warning_label.pack(side=tk.RIGHT, padx=10)
        
        # 更新当前玩家手牌
        for widget in self.player_hand_frame.winfo_children():
            widget.destroy()
        
        # 添加首回合提示
        if self.game.first_turn and self.game.current_player not in self.game.ai_players:
            tip_label = tk.Label(
                self.player_hand_frame,
                text=f"首回合必须包含最小牌: {self.game.first_card}",
                font=("Arial", 10, "bold"),
                bg="#2E8B57",
                fg="yellow"
            )
            tip_label.pack(side=tk.TOP, pady=5)
        
        # 创建卡牌按钮
        card_frame = tk.Frame(self.player_hand_frame, bg="#2E8B57")
        card_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        for card in state["current_player_hand"]:
            # 设置花色颜色
            suit_color = {
                '♠': 'black',  # 黑桃
                '♥': 'red',    # 红心
                '♣': 'black',  # 梅花
                '♦': 'red'     # 方块
            }.get(card[-1], 'black')
            
            # 创建卡牌按钮
            card_button = tk.Button(
                card_frame,
                text=card,
                font=("Arial", 10, "bold"),
                bg="white",
                fg=suit_color,
                width=4,
                height=2,
                relief=tk.RAISED if card not in self.selected_cards else tk.SUNKEN,
                borderwidth=2,
                command=lambda c=card: self.toggle_card_selection(c)
            )
            card_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        # 更新出牌历史
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete(1.0, tk.END)
        
        if state["last_played"]:
            player_id = self.game.last_played[0] if self.game.last_played else "?"
            player_type = "AI" if player_id in self.game.ai_players else "玩家"
            cards = ", ".join(state["last_played"])
            hand_type = state["last_hand_type"]
            self.history_text.insert(tk.END, f"{player_type} {player_id} 出牌: {cards} ({hand_type})\n")
        else:
            if state["first_turn"]:
                self.history_text.insert(tk.END, f"首回合开始! 必须包含最小牌: {self.game.first_card}\n")
            else:
                self.history_text.insert(tk.END, "获得出牌权\n")
        
        self.history_text.config(state=tk.DISABLED)
        
        # 更新对话区域
        self.dialogue_text.config(state=tk.NORMAL)
        self.dialogue_text.delete(1.0, tk.END)
        
        # 添加对话
        for player_id, message in state["dialogues"]:
            player_type = "AI" if player_id in self.game.ai_players else "玩家"
            self.dialogue_text.insert(tk.END, f"{player_type} {player_id}: {message}\n")
        
        self.dialogue_text.config(state=tk.DISABLED)
        
        # 滚动到对话底部
        self.dialogue_text.see(tk.END)
        
        # 如果游戏结束，显示获胜信息
        if self.game.finished:
            player_type = "AI" if self.game.winner in self.game.ai_players else "玩家"
            messagebox.showinfo("游戏结束", f"{player_type} {self.game.winner} 获胜!")
    
    def toggle_card_selection(self, card):
        """切换卡牌选择状态"""
        if card in self.selected_cards:
            self.selected_cards.remove(card)
        else:
            self.selected_cards.append(card)
        
        # 更新界面
        self.update_interface()
    
    def play_cards(self):
        """出牌操作"""
        if not self.selected_cards:
            messagebox.showwarning("警告", "请选择要出的牌")
            return
        
        # 首回合必须包含最小牌
        if self.game.first_turn:
            if self.game.first_card not in self.selected_cards:
                messagebox.showwarning("警告", f"首回合必须包含最小牌: {self.game.first_card}")
                return
        
        success, message = self.game.play_turn(self.selected_cards)
        if success:
            self.selected_cards = []
            self.update_interface()
            
            # 如果游戏没有结束，检查下一个玩家是否是AI
            if not self.game.finished and self.game.current_player in self.game.ai_players:
                self.root.after(1000, self.ai_play)  # 延迟1秒让AI思考
        else:
            messagebox.showerror("错误", f"出牌失败: {message}")
    
    def pass_turn(self):
        """过牌操作"""
        success, message = self.game.play_turn(None)
        if success:
            self.selected_cards = []
            self.update_interface()
            
            # 如果游戏没有结束，检查下一个玩家是否是AI
            if not self.game.finished and self.game.current_player in self.game.ai_players:
                self.root.after(1000, self.ai_play)  # 延迟1秒让AI思考
        else:
            messagebox.showerror("错误", f"过牌失败: {message}")
    
    def ai_play(self):
        """AI玩家回合"""
        if self.game.finished:
            return
        
        # 标记AI正在思考
        self.ai_thinking = True
        self.status_label.config(text=f"AI玩家 {self.game.current_player} 正在思考...")
        self.root.update()
        
        # 延迟一下，让玩家看到AI在思考
        self.root.after(1500, self.execute_ai_move)
    
    def execute_ai_move(self):
        """执行AI移动"""
        if self.game.finished:
            return
        
        # AI进行回合
        success, message = self.game.ai_play_turn()
        
        # 更新界面
        self.update_interface()
        
        # 添加AI操作到历史
        self.history_text.config(state=tk.NORMAL)
        if success:
            if self.game.last_played:
                cards = ", ".join(self.game.last_played[1])
                self.history_text.insert(tk.END, f"AI {self.game.current_player} 出牌: {cards}\n")
            else:
                self.history_text.insert(tk.END, f"AI {self.game.current_player} 选择过牌\n")
        else:
            self.history_text.insert(tk.END, f"AI {self.game.current_player} 操作失败: {message}\n")
        self.history_text.config(state=tk.DISABLED)
        
        # 滚动到历史底部
        self.history_text.see(tk.END)
        
        # 如果游戏没有结束，检查下一个玩家是否是AI
        if not self.game.finished and self.game.current_player in self.game.ai_players:
            self.root.after(1000, self.ai_play)  # 延迟1秒让下一个AI思考
        else:
            self.ai_thinking = False

def run() -> None:
    root = tk.Tk()
    BigTwoApp(root)
    root.mainloop()
