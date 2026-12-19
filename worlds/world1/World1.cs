using Godot;

public partial class World1 : Node2D
{
}

public partial class World1
{
    public override void _Ready()
    {
        GD.PrintErr("World: _Ready() loaded");
    }
}